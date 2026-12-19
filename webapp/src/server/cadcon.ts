/**
 * The bridge to the Python side.
 *
 * The web app owns no geometry logic. Everything it knows about shapes comes
 * from the `cadcon` CLI — the single documented interface of this repository
 * (`specifications/agent-interface/spec.md`) — invoked as a subprocess from
 * Astro SSR handlers. Nothing here parses a CAD file or reimplements a
 * parameter range; the CLI's `--json` payload is the only source.
 */
import { execFile } from 'node:child_process';
import { existsSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

export interface CadconResult {
  command: string;
  status: 'ok' | 'degraded' | 'error';
  summary: string;
  timestamp: string;
  facts: Record<string, unknown>;
  files: string[];
  report: string | null;
  notes: string[];
  data: Record<string, any>;
}

export interface ParameterSpec {
  name: string;
  type: 'number' | 'integer' | 'string' | 'boolean';
  default: number | string | boolean;
  minimum: number | null;
  maximum: number | null;
  step: number | null;
  unit: string;
  options: string[] | null;
  control: string;
  description: string;
}

export interface GeneratorSchema {
  generator: string;
  title: string;
  kind: '2d' | '3d';
  backend: string;
  /** Generators that build the same part on different backends share a family. */
  family: string;
  formats: string[];
  description: string;
  origin: 'builtin' | 'project';
  project: string | null;
  artifact_root: string;
  exposure: ProjectExposure | null;
  parameters: ParameterSpec[];
}

export interface GeneratorInfo {
  id: string;
  title: string;
  kind: '2d' | '3d';
  backend: string;
  family: string;
  formats: string[];
  available: boolean;
  description: string;
  origin: 'builtin' | 'project';
  project: string | null;
  artifact_root: string;
  exposure: ProjectExposure | null;
}

/** A project's `exposure` entry, as the CLI returns it. */
export interface ProjectExposure {
  editable: string[];
  preview?: string | null;
  draft?: DraftValues;
}

/** Parameter values used for a quick preview, such as a coarser grid. */
export type DraftValues = Record<string, number | string | boolean>;

/** Generation may be slow: a grid model at print spacing takes minutes. */
const GENERATE_TIMEOUT_MS = 900_000;

/** Repository root: the parent of `webapp/`, or `CAD_CONTEXT_ROOT` when set. */
export function repoRoot(): string {
  const override = process.env.CAD_CONTEXT_ROOT;
  if (override) return resolve(override);
  const here = dirname(fileURLToPath(import.meta.url)); // …/webapp/src/server
  let dir = here;
  for (let up = 0; up < 6; up += 1) {
    if (existsSync(join(dir, 'pyproject.toml'))) return dir;
    dir = dirname(dir);
  }
  return resolve(here, '../../..');
}

/**
 * How the CLI is launched. `uv run cadcon` is the documented invocation;
 * `CADCON_COMMAND` overrides it for an environment where `cadcon` is already
 * on PATH (e.g. an activated venv), so the app never hardcodes a runner.
 */
function launcher(): { file: string; prefix: string[] } {
  const override = process.env.CADCON_COMMAND;
  if (override) {
    const parts = override.split(' ').filter(Boolean);
    return { file: parts[0]!, prefix: parts.slice(1) };
  }
  return { file: 'uv', prefix: ['run', 'cadcon'] };
}

export class CadconError extends Error {
  readonly result?: CadconResult;
  readonly stderr?: string;

  // Plain fields, so `node --test` can load this file by type stripping.
  constructor(message: string, result?: CadconResult, stderr?: string) {
    super(message);
    this.result = result;
    this.stderr = stderr;
    this.name = 'CadconError';
  }
}

/** Run one `cadcon --json` command and return its parsed result payload. */
export function cadcon(args: string[], timeoutMs = 180_000): Promise<CadconResult> {
  const { file, prefix } = launcher();
  const argv = [...prefix, '--json', ...args];
  return new Promise((resolvePromise, reject) => {
    execFile(
      file,
      argv,
      {
        cwd: repoRoot(), timeout: timeoutMs, maxBuffer: 64 * 1024 * 1024, windowsHide: true,
        env: { ...process.env, PYTHONIOENCODING: 'utf-8' },
      },
      (error, stdout, stderr) => {
        let payload: CadconResult | undefined;
        try {
          payload = JSON.parse(stdout) as CadconResult;
        } catch {
          payload = undefined;
        }
        // A failing command still writes its result payload to stdout before
        // exiting non-zero, so an error carries the same structure as success.
        if (error && !payload) {
          reject(
            new CadconError(
              `${file} ${argv.join(' ')} failed: ${error.message}`,
              undefined,
              stderr,
            ),
          );
          return;
        }
        if (!payload) {
          reject(new CadconError('cadcon produced no JSON payload', undefined, stderr));
          return;
        }
        if (payload.status === 'error') {
          reject(new CadconError(payload.summary, payload, stderr));
          return;
        }
        resolvePromise(payload);
      },
    );
  });
}

/**
 * Answers that cannot change while the server runs (the registry, a parameter
 * schema, the workspace layout) are fetched once. Regeneration is never
 * cached — it is the whole point of the app.
 */
const memo = new Map<string, Promise<any>>();
function once<T>(key: string, produce: () => Promise<T>): Promise<T> {
  let hit = memo.get(key) as Promise<T> | undefined;
  if (!hit) {
    hit = produce().catch((err) => {
      memo.delete(key);
      throw err;
    });
    memo.set(key, hit);
  }
  return hit;
}

export function listGenerators(): Promise<GeneratorInfo[]> {
  return once('generators', async () => (await cadcon(['generators'])).data.generators);
}

export function generatorSchema(id: string): Promise<GeneratorSchema> {
  return once(`schema:${id}`, async () => (await cadcon(['schema', id])).data as GeneratorSchema);
}

export interface ProjectInfo {
  id?: string;
  working_root?: string;
  working_files?: string[];
  active: boolean;
  project: string | null;
  name?: string;
  description?: string;
  portfolio?: { entry: string; files: { path: string; available: boolean }[] } | null;
}

export interface ProjectPresentation {
  title: string;
  description: string;
  asset_count: number;
  stages: {
    id: string;
    title: string;
    description: string;
    state: 'reference' | 'history' | 'approved' | 'review';
    assets: { file: string; title: string; caption: string; wide: boolean;
      state?: 'reference' | 'history' | 'approved' | 'review' | null }[];
  }[];
}

export interface PublishedProject {
  id: string;
  publication_root: string;
  presentation?: ProjectPresentation | null;
  published: null | { name: string; description: string; source_identity: string;
    models: { id: string; file: string; generator: string }[];
    references?: { file: string }[] };
  releases: { date: string; status: string; note?: string; files: Record<string, string>;
    published_source_relation: 'legacy-untracked' | 'no-published-source' | 'same-source' | 'different-source' }[];
}

export async function publishedProject(id: string): Promise<PublishedProject> {
  return (await cadcon(['project', 'view', id])).data as PublishedProject;
}

export async function projectList(): Promise<{ id: string | null; name: string; available: boolean; registered: boolean; published_available?: boolean }[]> {
  return (await cadcon(['project', 'list'])).data.projects;
}

export async function projectInfo(): Promise<ProjectInfo> {
  return (await cadcon(['project', 'info'])).data as ProjectInfo;
}

/**
 * Serialize generation per generator.
 *
 * Geometry paths are fixed (`specifications/workspace-layout/spec.md`), so two
 * concurrent runs of the same generator would write the same file. The client
 * already keeps one request in flight; this makes a second browser tab safe
 * too.
 */
const queues = new Map<string, Promise<unknown>>();
export function serialized<T>(key: string, work: () => Promise<T>): Promise<T> {
  const previous = queues.get(key) ?? Promise.resolve();
  const next = previous.then(work, work);
  queues.set(
    key,
    next.catch(() => undefined),
  );
  return next;
}

export interface GenerateOutcome {
  status: string;
  files: Record<string, string>;
  metrics: Record<string, unknown>;
  skipped: Record<string, string>;
  params: Record<string, unknown>;
  cliMs: number;
}

/** Generate one shape: `cadcon generate <id> -p k=v … -f <format>`. */
export async function generate(
  generatorId: string,
  params: Record<string, unknown>,
  formats: string[],
): Promise<GenerateOutcome> {
  const args = ['generate', generatorId, '--no-measure'];
  for (const [key, value] of Object.entries(params)) args.push('-p', `${key}=${value}`);
  for (const format of formats) args.push('-f', format);
  return serialized(generatorId, async () => {
    const started = Date.now();
    const result = await cadcon(args, GENERATE_TIMEOUT_MS);
    return {
      status: result.status,
      files: result.data.files ?? {},
      metrics: result.data.metrics ?? {},
      skipped: result.data.skipped ?? {},
      params: result.data.params ?? {},
      cliMs: Date.now() - started,
    };
  });
}
