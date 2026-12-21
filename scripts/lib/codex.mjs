// GPT as an auditor, through the Codex CLI on the ChatGPT subscription (its own sign-in in ~/.codex; no API key). GPT
// only reads and reports: the sandbox is read-only, nothing may ask for approval, and web search, hooks, apps,
// memories and image generation are off. `codex exec` attaches images only (-i); the app server's turn/start also
// takes local audio (codex-rs/app-server-protocol/src/protocol/v2/turn.rs, UserInput::LocalAudio), so this talks to
// `codex app-server` over stdio JSON-RPC. No input type is a video (codex-rs/protocol/src/user_input.rs).
import { spawn } from "node:child_process";

export const GPT_MODEL = "gpt-6.3-astra";
export const GPT_EFFORT = "high";
const OFF = ["hooks", "apps", "image_generation", "memories"];
export const SERVER_ARGS = ["app-server", ...OFF.flatMap((f) => ["--disable", f])];

/** thread/start: read-only, never asks, not saved, no web search. */
export const threadParams = ({ cwd, model = GPT_MODEL, effort = GPT_EFFORT }) => ({
  model,
  cwd,
  sandbox: "read-only",
  approvalPolicy: "never",
  ephemeral: true,
  config: { web_search: "disabled", model_reasoning_effort: effort },
});

/** Without API keys, so Codex can only sign in with the subscription. */
export const codexEnv = (env) => Object.fromEntries(Object.entries(env).filter(([k]) => !/^(OPENAI|CODEX)_API_KEY$/.test(k)));

/** UserInput items (app-server protocol v2). */
export const text = (t) => ({ type: "text", text: t, text_elements: [] });
export const image = (path) => ({ type: "localImage", path, detail: "high" });
export const audio = (path) => ({ type: "localAudio", path });

/**
 * One ephemeral thread in `cwd`; `turns` are its user messages (each an array of UserInput), sent one after another.
 * Resolves with what the server said (streamed deltas left out: the completed items carry the whole text), the
 * thread/start answer first and the account's rate limits read before and after. A request from the server, i.e. an
 * approval, is refused.
 */
export const codexSession = ({ cwd, turns, model, effort, timeoutMin = 30 }) =>
  new Promise((resolve, reject) => {
    const child = spawn("codex", SERVER_ARGS, { cwd, env: codexEnv(process.env), stdio: ["pipe", "pipe", "pipe"] });
    const events = [];
    const pending = new Map();
    let next = 0;
    let buffer = "";
    let stderr = "";
    let finished = false;
    let turnEnded = null;
    const write = (message) => child.stdin.write(`${JSON.stringify(message)}\n`);
    const request = (method, params) =>
      new Promise((res, rej) => {
        next += 1;
        pending.set(next, { res, rej, method });
        write({ id: next, method, params });
      });
    const fail = (error) => {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      child.kill();
      reject(Object.assign(error, { events }));
    };
    const timer = setTimeout(() => fail(new Error(`codex: ${timeoutMin} dk içinde bitmedi`)), timeoutMin * 60_000);
    child.stderr.setEncoding("utf8");
    child.stderr.on("data", (chunk) => {
      stderr = (stderr + chunk).slice(-4000);
    });
    child.stdout.setEncoding("utf8");
    child.stdout.on("data", (chunk) => {
      buffer += chunk;
      for (let i = buffer.indexOf("\n"); i >= 0; i = buffer.indexOf("\n")) {
        const line = buffer.slice(0, i).trim();
        buffer = buffer.slice(i + 1);
        if (!line) continue;
        const message = JSON.parse(line);
        if (message.method && message.id !== undefined) {
          events.push({ refused: message.method, params: message.params });
          write({ id: message.id, error: { code: -32000, message: "read-only auditor: nothing is approved" } });
        } else if (message.id !== undefined) {
          const waiting = pending.get(message.id);
          pending.delete(message.id);
          if (message.error) waiting?.rej(new Error(`${waiting?.method}: ${message.error.message}`));
          else waiting?.res(message.result);
        } else if (!/delta$/i.test(message.method)) {
          events.push(message);
          if (message.method === "turn/completed") turnEnded?.(message.params.turn);
        }
      }
    });
    child.on("error", (e) => fail(new Error(`codex başlatılamadı: ${e.message}`)));
    child.on("close", (code) => fail(new Error(`codex app-server ${code} ile çıktı${stderr ? `: ${stderr.trim().split("\n").at(-1)}` : ""}`)));
    (async () => {
      await request("initialize", { clientInfo: { name: "video-generator", title: null, version: "1" }, capabilities: null });
      write({ method: "initialized" });
      events.push({ rateLimitsBefore: await request("account/rateLimits/read").catch(() => null) });
      const started = await request("thread/start", threadParams({ cwd, model, effort }));
      events.push({ threadStart: started });
      for (const input of turns) {
        const ended = new Promise((res) => {
          turnEnded = res;
        });
        await request("turn/start", { threadId: started.thread.id, input });
        const turn = await ended;
        if (turn.status !== "completed") throw new Error(`codex turu ${turn.status}${turn.error?.message ? `: ${turn.error.message}` : ""}`);
      }
      events.push({ rateLimitsAfter: await request("account/rateLimits/read").catch(() => null) });
      finished = true;
      clearTimeout(timer);
      child.kill();
      resolve(events);
    })().catch(fail);
  });
