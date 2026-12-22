// Runs Python in the browser with Pyodide (CPython compiled to WebAssembly). It lives in a worker, so a long
// or infinite loop can't freeze the page: the page simply terminates the worker and starts a new one.

const PYODIDE_VERSION = '0.28.3'
const INDEX_URL = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`

interface PyFunction {
  (...args: string[]): string
  destroy(): void
}

interface Pyodide {
  version: string
  runPython(code: string): unknown
  globals: { get(name: string): PyFunction }
}

type WorkerRequest =
  | { id: number; type: 'init'; runner: string }
  | { id: number; type: 'run'; code: string }
  | { id: number; type: 'test'; code: string; tests: string }
  | { id: number; type: 'console'; line: string }
  | { id: number; type: 'console-reset' }

const scope = self as unknown as {
  postMessage(message: unknown): void
  onmessage: ((event: MessageEvent<WorkerRequest>) => void) | null
}

let pyodide: Pyodide | null = null

/** Call one of the runner's functions; each returns a JSON string. */
const call = (name: string, ...args: string[]): unknown => {
  if (!pyodide) throw new Error('Python is not loaded yet.')
  const fn = pyodide.globals.get(name)
  try {
    return JSON.parse(fn(...args))
  } finally {
    fn.destroy()
  }
}

const init = async (runner: string): Promise<{ pyodide: string; python: string }> => {
  if (!pyodide) {
    const module = (await import(/* @vite-ignore */ `${INDEX_URL}pyodide.mjs`)) as {
      loadPyodide(options: { indexURL: string }): Promise<Pyodide>
    }
    pyodide = await module.loadPyodide({ indexURL: INDEX_URL })
  }
  pyodide.runPython(runner)
  return { pyodide: pyodide.version, python: String(pyodide.runPython('import sys; sys.version.split()[0]')) }
}

scope.onmessage = async ({ data }) => {
  try {
    let result: unknown
    switch (data.type) {
      case 'init':
        result = await init(data.runner)
        break
      case 'run':
        result = call('run_code', data.code)
        break
      case 'test':
        result = call('run_tests', data.code, data.tests)
        break
      case 'console':
        result = call('console_push', data.line)
        break
      case 'console-reset':
        result = call('console_reset')
        break
    }
    scope.postMessage({ id: data.id, ok: true, result })
  } catch (error) {
    scope.postMessage({ id: data.id, ok: false, error: error instanceof Error ? error.message : String(error) })
  }
}
