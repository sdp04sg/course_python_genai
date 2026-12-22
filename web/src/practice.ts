// In-browser Python practice: a code editor, test runner and terminal, backed by Pyodide in a worker.
// The page keeps its own state, and updates its panels in place so typing and focus are never disturbed.

export interface PracticeSection {
  heading: string
  text: string
  code?: string
  language?: string
}

export interface PracticeProblem {
  id: string
  title: string
  difficulty: string
  category: string
  prompt: string
  examples?: string
  hints: string[]
  solution: PracticeSection[]
  practice: { starter: string; tests: string; functions: string[] }
}

export interface PracticeUi {
  escapeHtml(value: string): string
  formatText(text: string): string
  formatInline(text: string): string
  renderCode(code: string, language: string): string
  difficultyBadge(difficulty: string): string
}

export interface PracticeContext {
  courseId: string | null
  courseTitle: string
  problem: PracticeProblem | null          // null: the free-form playground
  solved: boolean
  markSolved(problemId: string): void
  rerender(): void
  ui: PracticeUi
}

interface TestResult { name: string; passed: boolean; got?: string; expected?: string; error?: string; ms?: number }
interface TestReport { results: TestResult[]; passed: number; total: number; output: string; error: string | null; ms: number }
interface RunReport { ok: boolean; output: string; error: string | null; ms: number }
interface ConsoleReport { more: boolean; output: string }
type LineKind = 'in' | 'out' | 'err' | 'info'
type StatusKind = 'idle' | 'loading' | 'ready' | 'busy' | 'error'
type WorkerMessage =
  | { type: 'init'; runner: string }
  | { type: 'run'; code: string }
  | { type: 'test'; code: string; tests: string }
  | { type: 'console'; line: string }

const TIMEOUT_MS = 10_000
const PLAYGROUND_KEY = 'playground'
const PLAYGROUND_STARTER = `# A Python playground: write code, press Run (Ctrl+Enter), then explore it in the terminal below.
def fib(n: int) -> int:
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


print([fib(n) for n in range(10)])
`

class TimeoutError extends Error {}

/** Owns the worker: starts Pyodide on first use, applies a time limit, and restarts Python after a timeout. */
class PythonRunner {
  private worker: Worker | null = null
  private starting: Promise<void> | null = null
  private nextId = 1
  private pending = new Map<number, { resolve(value: unknown): void; reject(error: Error): void; timer: number }>()
  private readonly onStatus: (kind: StatusKind, text: string) => void

  constructor(onStatus: (kind: StatusKind, text: string) => void) {
    this.onStatus = onStatus
  }

  async request<T>(message: WorkerMessage): Promise<T> {
    await this.start()
    return this.send<T>(message, TIMEOUT_MS)
  }

  private start(): Promise<void> {
    this.starting ??= (async () => {
      this.onStatus('loading', 'Loading Python… (the first time takes a few seconds)')
      try {
        const response = await fetch('/api/practice/runner.py')
        if (!response.ok) throw new Error(`Couldn't load the test runner (${response.status}).`)
        const runnerSource = await response.text()
        const worker = new Worker(new URL('./pyworker.ts', import.meta.url), { type: 'module' })
        worker.onmessage = (event: MessageEvent<{ id: number; ok: boolean; result?: unknown; error?: string }>) => this.settle(event.data)
        worker.onerror = (event) => this.failAll(new Error(event.message || 'Python stopped unexpectedly.'))
        this.worker = worker
        const info = await this.send<{ pyodide: string; python: string }>({ type: 'init', runner: runnerSource }, 120_000)
        this.onStatus('ready', `Python ${info.python} ready`)
      } catch (error) {
        this.reset()
        const message = error instanceof Error ? error.message : String(error)
        this.onStatus('error', `Python didn't load: ${message}`)
        throw error
      }
    })()
    return this.starting
  }

  private send<T>(message: WorkerMessage, timeoutMs: number): Promise<T> {
    const worker = this.worker
    if (!worker) return Promise.reject(new Error('Python isn\'t running.'))
    return new Promise<T>((resolve, reject) => {
      const id = this.nextId++
      const timer = window.setTimeout(() => {
        this.pending.delete(id)
        this.reset()
        this.onStatus('idle', 'Python restarted after a timeout')
        reject(new TimeoutError(`Stopped after ${timeoutMs / 1000} seconds.`))
      }, timeoutMs)
      this.pending.set(id, { resolve: resolve as (value: unknown) => void, reject, timer })
      worker.postMessage({ id, ...message })
    })
  }

  private settle(data: { id: number; ok: boolean; result?: unknown; error?: string }): void {
    const entry = this.pending.get(data.id)
    if (!entry) return
    this.pending.delete(data.id)
    window.clearTimeout(entry.timer)
    if (data.ok) entry.resolve(data.result)
    else entry.reject(new Error(data.error ?? 'Python reported an error.'))
  }

  private failAll(error: Error): void {
    for (const [id, entry] of this.pending) {
      window.clearTimeout(entry.timer)
      entry.reject(error)
      this.pending.delete(id)
    }
  }

  private reset(): void {
    this.worker?.terminate()
    this.worker = null
    this.starting = null
    this.failAll(new Error('Python was restarted.'))
  }
}

// ----------------------------------------------------------------------------------- page state
let current: PracticeContext | null = null
let status: { kind: StatusKind; text: string } = { kind: 'idle', text: 'Python loads when you first run code' }
let terminal: { kind: LineKind; text: string }[] = [
  { kind: 'info', text: 'Python runs in your browser. Press Run to load your code here, then call your functions.' },
]
let consoleMore = false
let busy = false
const history: string[] = []
let historyIndex = 0
const codeCache = new Map<string, string>()
const reports = new Map<string, TestReport>()
const hintsShown = new Map<string, number>()
const answersShown = new Set<string>()

const runner = new PythonRunner((kind, text) => {
  status = { kind, text }
  paintStatus()
})

const keyFor = (ctx: PracticeContext): string => ctx.problem?.id ?? PLAYGROUND_KEY
const starterFor = (ctx: PracticeContext): string => ctx.problem?.practice.starter ?? PLAYGROUND_STARTER

const loadCode = (ctx: PracticeContext): string => {
  const key = keyFor(ctx)
  const cached = codeCache.get(key)
  if (cached !== undefined) return cached
  let saved: string | null = null
  try {
    saved = window.localStorage.getItem(`practice-code:${key}`)
  } catch {
    saved = null                                  // storage can be unavailable (private windows)
  }
  const code = saved ?? starterFor(ctx)
  codeCache.set(key, code)
  return code
}

const saveCode = (ctx: PracticeContext, code: string): void => {
  const key = keyFor(ctx)
  codeCache.set(key, code)
  try {
    window.localStorage.setItem(`practice-code:${key}`, code)
  } catch {
    // keeping it in memory is enough when storage is unavailable
  }
}

// ----------------------------------------------------------------------------------- rendering
const testCount = (problem: PracticeProblem): number =>
  problem.practice.tests.split('\n').filter((line) => line.startsWith('assert ')).length

const renderReport = (ctx: PracticeContext): string => {
  const { ui, problem } = ctx
  const report = problem ? reports.get(problem.id) : undefined
  if (!problem || !report) return ''
  if (report.error) {
    return `<div class="test-summary failed">Your code didn't run</div><pre class="test-error">${ui.escapeHtml(report.error)}</pre>`
  }
  const allPassed = report.total > 0 && report.passed === report.total
  const solvedAction = allPassed
    ? ctx.solved
      ? '<span class="solved-note">✓ Marked as solved</span>'
      : `<button type="button" class="primary-button" data-action="mark-solved">Mark as solved</button>`
    : ''
  const items = report.results
    .map((result) => {
      let detail = ''
      if (!result.passed) {
        detail = result.error
          ? `<p class="test-detail">${ui.escapeHtml(result.error)}</p>`
          : result.got !== undefined
            ? `<p class="test-detail">got <code>${ui.escapeHtml(result.got)}</code>, expected <code>${ui.escapeHtml(result.expected ?? '')}</code></p>`
            : ''
      }
      return `<li class="${result.passed ? 'pass' : 'fail'}"><span class="test-icon" aria-label="${result.passed ? 'passed' : 'failed'}">${result.passed ? '✓' : '✗'}</span><div><code>${ui.escapeHtml(result.name)}</code>${detail}</div></li>`
    })
    .join('')
  return `
    <div class="test-summary ${allPassed ? 'passed' : 'failed'}">
      <span>${allPassed ? '✓ All tests passed' : `${report.passed} of ${report.total} tests passed`}</span>
      <span class="test-time">${report.ms} ms</span>
    </div>
    ${solvedAction}
    <ul class="test-list">${items}</ul>`
}

const renderTerminalLines = (ui: PracticeUi): string =>
  terminal.map((line) => `<div class="terminal-line ${line.kind}">${ui.escapeHtml(line.text)}</div>`).join('')

const renderHints = (ctx: PracticeContext): string => {
  const { ui, problem } = ctx
  if (!problem || problem.hints.length === 0) return ''
  const shown = hintsShown.get(problem.id) ?? 0
  const hints = problem.hints
    .slice(0, shown)
    .map((hint, index) => `<li><span class="hint-number">Hint ${index + 1}</span>${ui.formatInline(hint)}</li>`)
    .join('')
  const more = shown < problem.hints.length
    ? `<button type="button" class="text-button" data-action="hint">Show hint ${shown + 1} of ${problem.hints.length}</button>`
    : ''
  return `${hints ? `<ul class="hint-list">${hints}</ul>` : ''}${more}`
}

export const renderPracticePage = (ctx: PracticeContext): string => {
  current = ctx
  const { ui, problem } = ctx
  const code = loadCode(ctx)
  const rows = Math.min(30, Math.max(14, code.split('\n').length + 2))
  const header = problem
    ? `
      <a class="back-link" href="#/problems/${encodeURIComponent(ctx.courseId ?? '')}/${encodeURIComponent(problem.id)}">← ${ui.escapeHtml(ctx.courseTitle)} problems</a>
      <p class="eyebrow">PRACTICE · ${ui.escapeHtml(problem.category.toUpperCase())}</p>
      <h2 class="lesson-title practice-title">${ui.escapeHtml(problem.title)} ${ui.difficultyBadge(problem.difficulty)}</h2>
      ${ui.formatText(problem.prompt)}
      ${problem.examples ? ui.renderCode(problem.examples, 'example') : ''}
      ${renderHints(ctx)}
      <p class="practice-note">Write ${problem.practice.functions.map((name) => `<code>${ui.escapeHtml(name)}</code>`).join(', ')} below. <strong>Run tests</strong> checks it against ${testCount(problem)} test cases; <strong>Run</strong> loads it into the terminal so you can call it yourself.</p>`
    : `
      <a class="back-link" href="#">← Home</a>
      <p class="eyebrow">PYTHON PLAYGROUND</p>
      <h2 class="lesson-title">Write and run Python in your browser</h2>
      <p class="lesson-summary">Python runs on your own device with Pyodide, so nothing is sent to a server. Press <strong>Run</strong> to execute the editor, then explore your variables and functions in the terminal.</p>`
  const answer = problem && answersShown.has(problem.id)
    ? `<div class="problem-solution">${problem.solution
        .map((section) => `<div class="solution-section"><h4>${ui.escapeHtml(section.heading)}</h4>${ui.formatText(section.text)}${section.code ? ui.renderCode(section.code, section.language ?? 'python') : ''}</div>`)
        .join('')}</div>`
    : ''
  return `
    <article class="lesson-view practice-page" data-practice-key="${ui.escapeHtml(keyFor(ctx))}">
      ${header}
      <div class="editor">
        <div class="code-label"><span>${problem ? 'solution.py' : 'playground.py'}</span><span id="py-status" class="py-status ${status.kind}">${ui.escapeHtml(status.text)}</span></div>
        <textarea id="code-editor" class="code-editor" rows="${rows}" spellcheck="false" autocapitalize="off" autocomplete="off" wrap="off" aria-label="Python code editor">${ui.escapeHtml(code)}</textarea>
      </div>
      <div class="practice-actions">
        ${problem ? '<button type="button" class="primary-button" data-action="test">Run tests</button>' : ''}
        <button type="button" class="${problem ? 'secondary-button' : 'primary-button'}" data-action="run">Run</button>
        <button type="button" class="secondary-button" data-action="reset">Reset</button>
        ${problem ? `<button type="button" class="secondary-button" data-action="answer">${answersShown.has(problem.id) ? 'Hide answer' : 'Show answer'}</button>` : ''}
        <span class="shortcut"><kbd>Ctrl</kbd> + <kbd>Enter</kbd> ${problem ? 'runs the tests' : 'runs the code'}</span>
      </div>
      <div id="test-results" class="test-results" aria-live="polite">${renderReport(ctx)}</div>
      <section class="terminal" aria-label="Python terminal">
        <div class="terminal-head"><span>Terminal</span><button type="button" class="terminal-clear" data-action="clear">Clear</button></div>
        <div id="terminal-output" class="terminal-output" role="log" aria-live="polite">${renderTerminalLines(ui)}</div>
        <form id="terminal-form" class="terminal-input">
          <label for="terminal-line" id="terminal-prompt">${consoleMore ? '...' : '&gt;&gt;&gt;'}</label>
          <input id="terminal-line" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Type Python and press Enter">
        </form>
      </section>
      ${answer}
    </article>`
}

// ----------------------------------------------------------------------------------- painting in place
const paintStatus = (): void => {
  const element = document.getElementById('py-status')
  if (!element) return
  element.className = `py-status ${status.kind}`
  element.textContent = status.text
}

const paintTerminal = (): void => {
  const output = document.getElementById('terminal-output')
  if (output && current) {
    output.innerHTML = renderTerminalLines(current.ui)
    output.scrollTop = output.scrollHeight
  }
  const prompt = document.getElementById('terminal-prompt')
  if (prompt) prompt.textContent = consoleMore ? '...' : '>>>'
}

const paintReport = (): void => {
  const element = document.getElementById('test-results')
  if (element && current) element.innerHTML = renderReport(current)
}

const addOutput = (text: string, kind: LineKind = 'out'): void => {
  const trimmed = text.replace(/\n$/, '')
  if (!trimmed) return
  const isError = kind === 'out' && /^Traceback \(most recent call last\)/m.test(trimmed)
  terminal.push({ kind: isError ? 'err' : kind, text: trimmed })
  if (terminal.length > 400) terminal = terminal.slice(-400)
}

const setBusy = (value: boolean): void => {
  busy = value
  document.querySelectorAll<HTMLButtonElement>('[data-action="test"], [data-action="run"]').forEach((button) => {
    button.disabled = value
  })
  if (value && status.kind === 'ready') {
    status = { kind: 'busy', text: 'Running…' }
    paintStatus()
  } else if (!value && status.kind === 'busy') {
    status = { kind: 'ready', text: 'Python ready' }
    paintStatus()
  }
}

const reportFailure = (error: unknown): void => {
  if (error instanceof TimeoutError) {
    addOutput(`${error.message} Is there an infinite loop? Python restarted, so press Run again to reload your code.`, 'err')
    consoleMore = false
  } else {
    addOutput(error instanceof Error ? error.message : String(error), 'err')
  }
}

const editorCode = (): string => document.querySelector<HTMLTextAreaElement>('#code-editor')?.value ?? ''

// ----------------------------------------------------------------------------------- actions
const runTests = async (ctx: PracticeContext): Promise<void> => {
  if (busy || !ctx.problem) return
  const problem = ctx.problem
  setBusy(true)
  try {
    const report = await runner.request<TestReport>({ type: 'test', code: editorCode(), tests: problem.practice.tests })
    reports.set(problem.id, report)
    if (report.output) {
      addOutput(`# output printed while testing ${problem.title}`, 'info')
      addOutput(report.output)
      paintTerminal()
    }
    paintReport()
  } catch (error) {
    reportFailure(error)
    paintTerminal()
  } finally {
    setBusy(false)
  }
}

const runCode = async (ctx: PracticeContext): Promise<void> => {
  if (busy) return
  setBusy(true)
  addOutput(`>>> # running ${ctx.problem ? 'solution.py' : 'playground.py'}`, 'info')
  paintTerminal()
  try {
    const result = await runner.request<RunReport>({ type: 'run', code: editorCode() })
    consoleMore = false
    addOutput(result.output)
    if (result.error) addOutput(result.error, 'err')
    else addOutput(`# finished in ${result.ms} ms; your definitions are loaded in this terminal`, 'info')
  } catch (error) {
    reportFailure(error)
  } finally {
    setBusy(false)
    paintTerminal()
  }
}

const sendConsole = async (line: string): Promise<void> => {
  addOutput(`${consoleMore ? '...' : '>>>'} ${line}`, 'in')
  if (line.trim()) {
    history.push(line)
    historyIndex = history.length
  }
  paintTerminal()
  try {
    const result = await runner.request<ConsoleReport>({ type: 'console', line })
    consoleMore = result.more
    addOutput(result.output)
  } catch (error) {
    reportFailure(error)
  }
  paintTerminal()
}

/** Insert text at the cursor, keeping the browser's undo history where possible. */
const insertText = (editor: HTMLTextAreaElement, text: string): void => {
  editor.focus()
  if (!document.execCommand('insertText', false, text)) {
    editor.setRangeText(text, editor.selectionStart, editor.selectionEnd, 'end')
    editor.dispatchEvent(new Event('input'))
  }
}

const handleEditorKey = (event: KeyboardEvent, editor: HTMLTextAreaElement, ctx: PracticeContext): void => {
  if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
    event.preventDefault()
    void (ctx.problem ? runTests(ctx) : runCode(ctx))
    return
  }
  const { value, selectionStart: start, selectionEnd: end } = editor
  const lineStart = value.lastIndexOf('\n', start - 1) + 1
  if (event.key === 'Tab') {
    event.preventDefault()
    if (start === end && !event.shiftKey) {
      insertText(editor, '    ')
      return
    }
    const lines = value.slice(lineStart, end).split('\n')
    const changed = (event.shiftKey ? lines.map((line) => line.replace(/^ {1,4}/, '')) : lines.map((line) => `    ${line}`)).join('\n')
    editor.setSelectionRange(lineStart, end)
    insertText(editor, changed)
    editor.setSelectionRange(lineStart, lineStart + changed.length)
    return
  }
  if (event.key === 'Enter' && !event.shiftKey && !event.altKey) {
    const line = value.slice(lineStart, start)
    let indent = /^[ \t]*/.exec(line)?.[0] ?? ''
    if (/:\s*(#.*)?$/.test(line)) indent += '    '
    event.preventDefault()
    insertText(editor, `\n${indent}`)
  }
}

export const attachPracticeHandlers = (ctx: PracticeContext): void => {
  current = ctx
  const page = document.querySelector<HTMLElement>('.practice-page')
  const editor = document.querySelector<HTMLTextAreaElement>('#code-editor')
  if (!page || !editor) return

  editor.addEventListener('input', () => saveCode(ctx, editor.value))
  editor.addEventListener('keydown', (event) => handleEditorKey(event, editor, ctx))

  page.addEventListener('click', (event) => {
    const target = (event.target as HTMLElement).closest<HTMLElement>('[data-action]')
    if (!target) return
    const problem = ctx.problem
    switch (target.dataset.action) {
      case 'test':
        void runTests(ctx)
        break
      case 'run':
        void runCode(ctx)
        break
      case 'reset':
        if (window.confirm('Replace your code with the starter code?')) {
          editor.value = starterFor(ctx)
          saveCode(ctx, editor.value)
          if (problem) reports.delete(problem.id)
          paintReport()
        }
        break
      case 'answer':
        if (problem) {
          if (answersShown.has(problem.id)) answersShown.delete(problem.id)
          else answersShown.add(problem.id)
          ctx.rerender()
        }
        break
      case 'hint':
        if (problem) {
          hintsShown.set(problem.id, (hintsShown.get(problem.id) ?? 0) + 1)
          ctx.rerender()
        }
        break
      case 'mark-solved':
        if (problem) ctx.markSolved(problem.id)
        break
      case 'clear':
        terminal = []
        paintTerminal()
        break
    }
  })

  const input = document.querySelector<HTMLInputElement>('#terminal-line')
  document.querySelector<HTMLFormElement>('#terminal-form')?.addEventListener('submit', (event) => {
    event.preventDefault()
    if (!input) return
    const line = input.value
    input.value = ''
    void sendConsole(line)
  })
  input?.addEventListener('keydown', (event) => {
    if (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') return
    event.preventDefault()
    historyIndex = Math.max(0, Math.min(history.length, historyIndex + (event.key === 'ArrowUp' ? -1 : 1)))
    input.value = history[historyIndex] ?? ''
  })

  const output = document.getElementById('terminal-output')
  if (output) output.scrollTop = output.scrollHeight
}
