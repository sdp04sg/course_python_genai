"""Frontend machine-coding interview problems for React.

Each solution is a TypeScript/React module followed by its Vitest + Testing Library tests,
with every file marked by a `// filename` comment line.
"""

from app.content._build import problem, section

LOGIC = "State and logic"
COMPONENTS = "Components"
DATA = "Hooks and data"
INPUTS = "Forms and inputs"
STORES = "State management"


def machine(
    id: str,
    title: str,
    difficulty: str,
    category: str,
    tags: list[str],
    lessons: list[str],
    prompt: str,
    hints: list[str],
    approach: str,
    code: str,
    look_for: str,
    follow_ups: str,
) -> dict:
    return problem(
        id,
        title,
        difficulty,
        category,
        prompt,
        hints,
        [
            section("Approach", approach),
            section("Solution and tests", "The component (or hook) first, then its tests. Run them with `npx vitest`.", code, "tsx"),
            section("What interviewers look for", look_for),
            section("Follow-up questions", follow_ups),
        ],
        lessons,
        tags=tags,
    )


PROBLEMS = [
    machine(
        "react-cart-totals", "Cart Totals with Coupons and Shipping", "Easy", LOGIC, ["Pure functions", "Money in cents"],
        ["react-context-reducer", "react-redux-store"],
        "Write the pure function behind a shopping cart's summary. Given cart lines (unit price in cents and quantity) and an optional coupon, return the subtotal, discount, shipping and total, all in integer cents. A coupon is either a percentage or a fixed amount, optionally with a minimum spend. Shipping costs $4.99 but is free when the discounted subtotal reaches $50, and an empty cart costs nothing.",
        [
            "Keep money in integer cents to avoid floating-point errors such as 0.1 + 0.2.",
            "Model the coupon as a discriminated union, and clamp the discount so the total can never go negative.",
        ],
        "Separate the calculation from the UI: a pure function is trivial to test and can run on both the client (for display) and the server (for the real charge). Work in integer cents, round percentage discounts once, clamp the discount to the subtotal, and decide shipping from the discounted amount. Validate inputs and throw on impossible values instead of producing a wrong total.",
        r'''
        // cart.ts
        export interface Line { priceCents: number; qty: number }
        export type Coupon =
          | { kind: 'percent'; percent: number; minSpendCents?: number }
          | { kind: 'fixed'; amountCents: number; minSpendCents?: number }
        export interface Totals { subtotal: number; discount: number; shipping: number; total: number }

        const FREE_SHIPPING_FROM = 5000
        const SHIPPING = 499

        export function cartTotals(lines: Line[], coupon?: Coupon): Totals {
          for (const { priceCents, qty } of lines) {
            if (![priceCents, qty].every((n) => Number.isInteger(n) && n >= 0)) {
              throw new RangeError('prices and quantities must be non-negative integers')
            }
          }
          const subtotal = lines.reduce((sum, l) => sum + l.priceCents * l.qty, 0)
          let discount = 0
          if (coupon && subtotal >= (coupon.minSpendCents ?? 0)) {
            discount = coupon.kind === 'percent' ? Math.round((subtotal * coupon.percent) / 100) : coupon.amountCents
            discount = Math.min(discount, subtotal)                 // the total can't go negative
          }
          const afterDiscount = subtotal - discount
          const shipping = subtotal === 0 || afterDiscount >= FREE_SHIPPING_FROM ? 0 : SHIPPING
          return { subtotal, discount, shipping, total: afterDiscount + shipping }
        }

        // cart.test.ts
        import { describe, expect, it } from 'vitest'
        import { cartTotals } from './cart'

        describe('cartTotals', () => {
          const lines = [{ priceCents: 1999, qty: 2 }, { priceCents: 500, qty: 1 }]     // $44.98

          it('adds shipping below the free-shipping threshold', () => {
            expect(cartTotals(lines)).toEqual({ subtotal: 4498, discount: 0, shipping: 499, total: 4997 })
          })
          it('rounds percentage discounts to whole cents', () => {
            expect(cartTotals([{ priceCents: 999, qty: 1 }], { kind: 'percent', percent: 15 }).discount).toBe(150)  // 149.85
          })
          it('respects the minimum spend and never discounts below zero', () => {
            expect(cartTotals(lines, { kind: 'fixed', amountCents: 1000, minSpendCents: 5000 }).discount).toBe(0)
            expect(cartTotals([{ priceCents: 300, qty: 1 }], { kind: 'fixed', amountCents: 1000 }))
              .toEqual({ subtotal: 300, discount: 300, shipping: 499, total: 499 })
          })
          it('decides free shipping after the discount; an empty cart is free', () => {
            expect(cartTotals([{ priceCents: 6000, qty: 1 }]).shipping).toBe(0)
            expect(cartTotals([{ priceCents: 6000, qty: 1 }], { kind: 'fixed', amountCents: 2000 }).shipping).toBe(499)
            expect(cartTotals([])).toEqual({ subtotal: 0, discount: 0, shipping: 0, total: 0 })
          })
          it('rejects fractional cents', () => {
            expect(() => cartTotals([{ priceCents: 1.5, qty: 1 }])).toThrow(RangeError)
          })
        })
        ''',
        "- Integer cents (or a decimal library), never floats, for money.\n"
        "- Business rules isolated in a pure, tested function rather than buried in components.\n"
        "- Edge cases: empty cart, discount larger than the subtotal, rounding, the minimum spend.\n"
        "- Awareness that the server recalculates the real amount; client totals are only for display.",
        "- How would you support several coupons at once? Define the order in which they apply and whether they stack, and test each combination.\n"
        "- How would you show prices in the user's currency? Format with `Intl.NumberFormat` and the right currency code, but calculate on the server in the currency you charge.\n"
        "- Where else must this logic run? On the server, which is the source of truth for the amount charged.",
    ),
    machine(
        "react-star-rating", "Accessible Star Rating", "Easy", COMPONENTS, ["Accessibility", "Controlled component"],
        ["react-state", "react-production"],
        "Build a `StarRating` component: five stars, where clicking a star sets the rating, hovering previews it, and keyboard and screen-reader users can use it too. It should be a controlled component (`value` and `onChange` props).",
        [
            "Instead of clickable `<span>`s, what native element already supports keyboard selection of one option from several?",
            "Keep the hover preview in local state, separate from the controlled value.",
        ],
        "Build it from native radio inputs inside a `<fieldset>` with a `<legend>`: one choice from several, arrow-key navigation and screen-reader announcements come for free. Hide the inputs visually (not with `display: none`) and draw stars in `aria-hidden` spans, with visually hidden text such as '4 stars' as each option's accessible name. The current value comes from props; the hover preview is local state reset on mouse leave.",
        r'''
        // StarRating.tsx
        import { useState } from 'react'

        export function StarRating({ value, onChange, max = 5, label = 'Rating' }:
          { value: number; onChange: (value: number) => void; max?: number; label?: string }) {
          const [hover, setHover] = useState(0)
          const shown = hover || value
          return (
            <fieldset className="stars" onMouseLeave={() => setHover(0)}>
              <legend>{label}</legend>
              {Array.from({ length: max }, (_, i) => i + 1).map((star) => (
                <label key={star} onMouseEnter={() => setHover(star)}>
                  <input type="radio" name={label} value={star} checked={value === star}
                         onChange={() => onChange(star)} className="visually-hidden" />
                  <span aria-hidden="true">{star <= shown ? '★' : '☆'}</span>
                  <span className="visually-hidden">{star} {star === 1 ? 'star' : 'stars'}</span>
                </label>
              ))}
            </fieldset>
          )
        }

        // StarRating.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { useState } from 'react'
        import { expect, it } from 'vitest'
        import { StarRating } from './StarRating'

        function Harness() {
          const [value, setValue] = useState(0)
          return <><StarRating value={value} onChange={setValue} /><p>Selected: {value}</p></>
        }

        it('selects a rating by clicking a star', async () => {
          render(<Harness />)
          await userEvent.setup().click(screen.getByRole('radio', { name: '4 stars' }))
          expect(screen.getByText('Selected: 4')).toBeInTheDocument()
          expect(screen.getByRole('radio', { name: '4 stars' })).toBeChecked()
          expect(screen.getAllByText('★')).toHaveLength(4)
        })

        it('previews on hover without changing the value', async () => {
          const user = userEvent.setup()
          render(<Harness />)
          await user.hover(screen.getByRole('radio', { name: '5 stars' }).closest('label')!)
          expect(screen.getAllByText('★')).toHaveLength(5)
          expect(screen.getByText('Selected: 0')).toBeInTheDocument()
          await user.unhover(screen.getByRole('group', { name: 'Rating' }))
          expect(screen.queryAllByText('★')).toHaveLength(0)
        })
        ''',
        "- Native, semantic elements first: radios inside a fieldset with a legend, instead of divs with click handlers.\n"
        "- A controlled API (`value`/`onChange`) with only presentation state (hover) kept inside.\n"
        "- Accessible names for each option, with decorative stars hidden from assistive technology.\n"
        "- Tests that select elements by role and name, the way users find them.",
        "- How would you support half stars? Use ten radio options with half-step values, or a slider (`role=\"slider\"`) with `aria-valuenow`.\n"
        "- How would you show a read-only average such as 4.3? Render it as text ('Rated 4.3 out of 5') with decorative stars, not as an input.",
    ),
    machine(
        "react-todo-filters", "To-do List with Filters and Persistence", "Easy", COMPONENTS, ["State", "localStorage"],
        ["react-state", "react-hooks"],
        "Build a to-do list: add items, toggle them done, filter by All, Active or Done, show how many items are left, clear the completed ones, and keep the list in localStorage across reloads.",
        [
            "Keep one array of to-dos in state; the visible list and the 'items left' count are derived from it during render.",
            "Load from localStorage lazily in the `useState` initialiser, and save with an effect.",
        ],
        "Store the to-dos (with stable IDs from `crypto.randomUUID()`) and the current filter in state. Derive the visible items and the remaining count instead of storing them. Update immutably with `map` and `filter`. Persist with a lazy initial state read and an effect that writes whenever the list changes. Use a form so that Enter adds an item, and ignore blank input.",
        r'''
        // Todos.tsx
        import { useEffect, useState, type FormEvent } from 'react'

        interface Todo { id: string; text: string; done: boolean }
        type Filter = 'all' | 'active' | 'done'

        export function Todos() {
          const [todos, setTodos] = useState<Todo[]>(() => JSON.parse(localStorage.getItem('todos') ?? '[]') as Todo[])
          const [filter, setFilter] = useState<Filter>('all')
          const [text, setText] = useState('')

          useEffect(() => { localStorage.setItem('todos', JSON.stringify(todos)) }, [todos])

          const visible = todos.filter((t) => (filter === 'all' ? true : filter === 'done' ? t.done : !t.done))
          const left = todos.filter((t) => !t.done).length

          function add(event: FormEvent) {
            event.preventDefault()
            if (!text.trim()) return
            setTodos((current) => [...current, { id: crypto.randomUUID(), text: text.trim(), done: false }])
            setText('')
          }

          return (
            <section>
              <form onSubmit={add}>
                <input aria-label="New to-do" value={text} onChange={(e) => setText(e.target.value)} />
                <button>Add</button>
              </form>
              <ul>
                {visible.map((t) => (
                  <li key={t.id}>
                    <label>
                      <input type="checkbox" checked={t.done}
                             onChange={() => setTodos((current) => current.map((x) => (x.id === t.id ? { ...x, done: !x.done } : x)))} />
                      {t.text}
                    </label>
                  </li>
                ))}
              </ul>
              <p>{left} {left === 1 ? 'item' : 'items'} left</p>
              {(['all', 'active', 'done'] as const).map((f) => (
                <button key={f} aria-pressed={filter === f} onClick={() => setFilter(f)}>{f}</button>
              ))}
              <button onClick={() => setTodos((current) => current.filter((t) => !t.done))}>Clear done</button>
            </section>
          )
        }

        // Todos.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { beforeEach, expect, it } from 'vitest'
        import { Todos } from './Todos'

        beforeEach(() => localStorage.clear())

        it('adds, completes, filters and clears to-dos', async () => {
          const user = userEvent.setup()
          render(<Todos />)
          await user.type(screen.getByLabelText('New to-do'), 'Buy milk{Enter}')
          await user.type(screen.getByLabelText('New to-do'), 'Write tests{Enter}')
          await user.type(screen.getByLabelText('New to-do'), '   {Enter}')           // blank: ignored
          expect(screen.getByText('2 items left')).toBeInTheDocument()

          await user.click(screen.getByLabelText('Buy milk'))
          expect(screen.getByText('1 item left')).toBeInTheDocument()
          await user.click(screen.getByRole('button', { name: 'done' }))
          expect(screen.getAllByRole('listitem')).toHaveLength(1)
          await user.click(screen.getByRole('button', { name: 'Clear done' }))
          await user.click(screen.getByRole('button', { name: 'all' }))
          expect(screen.getAllByRole('listitem').map((li) => li.textContent)).toEqual(['Write tests'])
        })

        it('restores the list after a reload', async () => {
          const user = userEvent.setup()
          const { unmount } = render(<Todos />)
          await user.type(screen.getByLabelText('New to-do'), 'Persist me{Enter}')
          unmount()
          render(<Todos />)
          expect(screen.getByLabelText('Persist me')).toBeInTheDocument()
        })
        ''',
        "- A single source of truth, with derived values (visible items, count) computed during render.\n"
        "- Immutable updates and stable keys from generated IDs, not indexes.\n"
        "- Small UX details: Enter to add, ignoring blanks, correct pluralisation, `aria-pressed` on filter buttons.\n"
        "- Persistence with a lazy initialiser instead of reading localStorage on every render.",
        "- Where would you keep the filter so that it survives a reload or can be shared? In the URL (`?filter=done`).\n"
        "- How would you add editing and drag-to-reorder? Add an `editing` ID in state, and use a sortable library that supports keyboard reordering.\n"
        "- How would you sync with a server? Move the list into TanStack Query with optimistic mutations.",
    ),
    machine(
        "react-accordion", "Accessible Accordion", "Easy", COMPONENTS, ["ARIA", "Props design"],
        ["react-components", "react-patterns"],
        "Build an FAQ accordion: each item has a heading button that shows or hides its answer. By default, opening one item closes the others; with an `allowMultiple` prop, several can be open. It must work with the keyboard and announce its state to screen readers.",
        [
            "Store the set of open item IDs; single mode simply replaces the set.",
            "Each header is a `<button>` with `aria-expanded` and `aria-controls` pointing at its panel.",
        ],
        "Keep a `Set` of open IDs in state; toggling either replaces it (single mode) or adds and removes (multiple mode). Render each header as a real button inside a heading element, with `aria-expanded` reflecting the state and `aria-controls` linking to the panel's ID (generated with `useId` so several accordions on one page don't clash). Use the `hidden` attribute on closed panels so they're also hidden from assistive technology.",
        r'''
        // Accordion.tsx
        import { useId, useState } from 'react'

        interface Item { id: string; title: string; content: string }

        export function Accordion({ items, allowMultiple = false }: { items: Item[]; allowMultiple?: boolean }) {
          const [open, setOpen] = useState<Set<string>>(new Set())
          const baseId = useId()

          function toggle(id: string) {
            setOpen((current) => {
              const next = new Set(allowMultiple ? current : [])
              if (current.has(id)) next.delete(id)
              else next.add(id)
              return next
            })
          }

          return (
            <div>
              {items.map((item) => {
                const expanded = open.has(item.id)
                const panelId = `${baseId}-${item.id}`
                return (
                  <div key={item.id}>
                    <h3>
                      <button aria-expanded={expanded} aria-controls={panelId} onClick={() => toggle(item.id)}>
                        {item.title}
                      </button>
                    </h3>
                    <div id={panelId} role="region" aria-label={item.title} hidden={!expanded}>{item.content}</div>
                  </div>
                )
              })}
            </div>
          )
        }

        // Accordion.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { expect, it } from 'vitest'
        import { Accordion } from './Accordion'

        const items = [
          { id: 'ship', title: 'Shipping', content: 'Ships in 2 days.' },
          { id: 'returns', title: 'Returns', content: '30-day returns.' },
        ]

        it('opens one item at a time by default', async () => {
          const user = userEvent.setup()
          render(<Accordion items={items} />)
          await user.click(screen.getByRole('button', { name: 'Shipping' }))
          expect(screen.getByRole('button', { name: 'Shipping' })).toHaveAttribute('aria-expanded', 'true')
          expect(screen.getByText('Ships in 2 days.')).toBeVisible()
          await user.click(screen.getByRole('button', { name: 'Returns' }))
          expect(screen.getByText('Ships in 2 days.')).not.toBeVisible()
          expect(screen.getByText('30-day returns.')).toBeVisible()
        })

        it('keeps several open with allowMultiple, and works with the keyboard', async () => {
          const user = userEvent.setup()
          render(<Accordion items={items} allowMultiple />)
          await user.tab()
          await user.keyboard('{Enter}')                                     // opens Shipping
          await user.tab()
          await user.keyboard(' ')                                           // Space opens Returns
          expect(screen.getByText('Ships in 2 days.')).toBeVisible()
          expect(screen.getByText('30-day returns.')).toBeVisible()
        })
        ''',
        "- Real buttons inside headings, so keyboard support and heading navigation come for free.\n"
        "- Correct ARIA: `aria-expanded`, `aria-controls`, and panels hidden with the `hidden` attribute.\n"
        "- A simple state model (a set of open IDs) that supports both modes without duplicated logic.\n"
        "- `useId` for IDs that stay unique with several instances and server rendering.",
        "- How would you let the parent control which items are open? Accept optional `openIds` and `onOpenChange` props (the controlled/uncontrolled pattern).\n"
        "- How would you animate opening and closing? Animate the panel's height (or use the native `<details>` element with CSS), and respect `prefers-reduced-motion`.",
    ),
    machine(
        "react-debounced-search", "Debounced Search with Cancellation", "Medium", DATA, ["Debounce", "AbortController"],
        ["react-effects", "react-hooks"],
        "Build a product search box that queries `/api/search?q=...` as the user types. Don't send a request on every keystroke: wait until typing pauses for 300 ms. Show loading, 'no results' and error states, and never let an older, slower response overwrite a newer one.",
        [
            "Debounce the query value with a custom hook, then fetch in an effect that depends on the debounced value.",
            "Abort the previous request in the effect's cleanup; ignore aborted requests in the catch block.",
        ],
        "Split the problem in two. A `useDebouncedValue(query, 300)` hook delays the value until typing pauses. An effect keyed on the debounced value fetches the results with an `AbortController`, aborting the previous request in its cleanup, so a slow, stale response can never overwrite newer results. Skip the request for empty or very short queries, encode the query with `encodeURIComponent`, and model the state as a discriminated union.",
        r'''
        // Search.tsx
        import { useEffect, useState } from 'react'

        export function useDebouncedValue<T>(value: T, delayMs: number): T {
          const [debounced, setDebounced] = useState(value)
          useEffect(() => {
            const id = setTimeout(() => setDebounced(value), delayMs)
            return () => clearTimeout(id)
          }, [value, delayMs])
          return debounced
        }

        type Result =
          | { status: 'idle' }
          | { status: 'loading' }
          | { status: 'error' }
          | { status: 'done'; items: string[] }

        export function Search() {
          const [query, setQuery] = useState('')
          const debounced = useDebouncedValue(query.trim(), 300)
          const [result, setResult] = useState<Result>({ status: 'idle' })

          useEffect(() => {
            if (debounced.length < 2) {
              setResult({ status: 'idle' })
              return
            }
            const controller = new AbortController()
            setResult({ status: 'loading' })
            fetch(`/api/search?q=${encodeURIComponent(debounced)}`, { signal: controller.signal })
              .then((r) => (r.ok ? (r.json() as Promise<string[]>) : Promise.reject(new Error(String(r.status)))))
              .then((items) => setResult({ status: 'done', items }))
              .catch(() => { if (!controller.signal.aborted) setResult({ status: 'error' }) })
            return () => controller.abort()
          }, [debounced])

          return (
            <div>
              <input aria-label="Search products" value={query} onChange={(e) => setQuery(e.target.value)} />
              {result.status === 'loading' && <p>Searching…</p>}
              {result.status === 'error' && <p role="alert">Search failed. Try again.</p>}
              {result.status === 'done' && (result.items.length === 0
                ? <p>No products found.</p>
                : <ul>{result.items.map((item) => <li key={item}>{item}</li>)}</ul>)}
            </div>
          )
        }

        // Search.test.tsx
        import { act, render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { afterEach, beforeEach, expect, it, vi } from 'vitest'
        import { Search } from './Search'

        // shouldAdvanceTime lets findBy... queries keep polling while we control the debounce clock
        beforeEach(() => vi.useFakeTimers({ shouldAdvanceTime: true }))
        afterEach(() => {
          vi.useRealTimers()
          vi.unstubAllGlobals()
        })

        it('sends one request after typing pauses, with the final query', async () => {
          const fetchMock = vi.fn(async () => new Response(JSON.stringify(['Keyboard', 'Keycap set'])))
          vi.stubGlobal('fetch', fetchMock)
          const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
          render(<Search />)
          await user.type(screen.getByLabelText('Search products'), 'key')
          expect(fetchMock).not.toHaveBeenCalled()                       // still typing
          await act(async () => { vi.advanceTimersByTime(300) })
          expect(fetchMock).toHaveBeenCalledTimes(1)
          expect(fetchMock.mock.calls[0]).toContain('/api/search?q=key')
          expect(await screen.findByText('Keycap set')).toBeInTheDocument()
        })

        it('shows an empty state and an error state', async () => {
          vi.stubGlobal('fetch', vi.fn(async () => new Response('[]')))
          const user = userEvent.setup({ advanceTimers: vi.advanceTimersByTime })
          render(<Search />)
          await user.type(screen.getByLabelText('Search products'), 'zzz')
          await act(async () => { vi.advanceTimersByTime(300) })
          expect(await screen.findByText('No products found.')).toBeInTheDocument()

          vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 500 })))
          await user.type(screen.getByLabelText('Search products'), 'z')
          await act(async () => { vi.advanceTimersByTime(300) })
          expect(await screen.findByRole('alert')).toHaveTextContent('Search failed')
        })
        ''',
        "- Debouncing and cancellation are separate concerns: a reusable debounce hook plus an abortable fetch.\n"
        "- No race conditions: earlier requests are aborted, and aborted requests never set state.\n"
        "- Complete UI states: idle, loading, empty, error and results.\n"
        "- Tests with fake timers that prove only one request is sent.",
        "- Debounce or throttle? Debounce waits for a pause (search); throttle limits the rate (scroll and resize handlers).\n"
        "- How would you cache results for queries typed before? Use TanStack Query with the query as part of the key, or a small `Map` cache.\n"
        "- How would you highlight the matched text and support keyboard selection? That's the autocomplete problem.",
    ),
    machine(
        "react-use-fetch", "A useFetch Hook", "Medium", DATA, ["Custom hooks", "Generics"],
        ["react-effects", "react-hooks"],
        "Write a reusable `useFetch<T>(url)` hook that returns the request status, the data or the error, and a `refetch` function. It must abort requests when the URL changes or the component unmounts, do nothing when the URL is `null`, and treat non-2xx responses as errors.",
        [
            "Return a discriminated union so that `data` only exists when `status === 'success'`.",
            "A counter in state that `refetch` increments can be an extra effect dependency to trigger a reload.",
        ],
        "Model the result as `idle | loading | error | success`. The effect depends on the URL and a `reloadKey` counter: it starts a fetch with an `AbortController`, checks `response.ok`, and aborts in the cleanup. `refetch` increments the counter. A `null` URL means 'not yet' (for example while waiting for a user ID) and resets to idle. Generics let callers say what type they expect; validate the data at the boundary if the API isn't trusted.",
        r'''
        // useFetch.ts
        import { useCallback, useEffect, useState } from 'react'

        export type FetchState<T> =
          | { status: 'idle' }
          | { status: 'loading' }
          | { status: 'error'; error: Error }
          | { status: 'success'; data: T }

        export function useFetch<T>(url: string | null) {
          const [state, setState] = useState<FetchState<T>>({ status: 'idle' })
          const [reloadKey, setReloadKey] = useState(0)

          useEffect(() => {
            if (url === null) {
              setState({ status: 'idle' })
              return
            }
            const controller = new AbortController()
            setState({ status: 'loading' })
            fetch(url, { signal: controller.signal })
              .then(async (response) => {
                if (!response.ok) throw new Error(`HTTP ${response.status}`)
                setState({ status: 'success', data: (await response.json()) as T })
              })
              .catch((error: unknown) => {
                if (controller.signal.aborted) return
                setState({ status: 'error', error: error instanceof Error ? error : new Error(String(error)) })
              })
            return () => controller.abort()
          }, [url, reloadKey])

          const refetch = useCallback(() => setReloadKey((k) => k + 1), [])
          return { ...state, refetch }
        }

        // useFetch.test.tsx
        import { act, renderHook, waitFor } from '@testing-library/react'
        import { afterEach, expect, it, vi } from 'vitest'
        import { useFetch } from './useFetch'

        afterEach(() => vi.unstubAllGlobals())

        it('loads data, refetches on demand, and stays idle for a null URL', async () => {
          let calls = 0
          vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({ visits: ++calls }))))
          const { result, rerender } = renderHook(({ url }) => useFetch<{ visits: number }>(url), {
            initialProps: { url: '/api/stats' as string | null },
          })
          await waitFor(() => expect(result.current.status).toBe('success'))
          expect(result.current.status === 'success' && result.current.data.visits).toBe(1)

          act(() => result.current.refetch())
          await waitFor(() => expect(result.current.status === 'success' && result.current.data.visits).toBe(2))

          rerender({ url: null })
          expect(result.current.status).toBe('idle')
        })

        it('reports HTTP errors and aborts on unmount', async () => {
          const signals: AbortSignal[] = []
          vi.stubGlobal('fetch', vi.fn((_url: string, init: RequestInit) => {
            signals.push(init.signal!)
            return Promise.resolve(new Response('nope', { status: 404 }))
          }))
          const { result, unmount } = renderHook(() => useFetch('/api/missing'))
          await waitFor(() => expect(result.current.status).toBe('error'))
          expect(result.current.status === 'error' && result.current.error.message).toBe('HTTP 404')
          unmount()
          expect(signals.at(-1)?.aborted).toBe(true)
        })
        ''',
        "- A typed, discriminated return value that makes impossible states impossible.\n"
        "- Correct effect hygiene: abort on change and unmount, and no state updates from aborted requests.\n"
        "- Treating non-2xx responses as errors (fetch only rejects on network failures).\n"
        "- Honest trade-offs: in production you'd usually reach for TanStack Query, which adds caching, retries and deduplication.",
        "- How would you add caching between components? Store responses in a module-level Map keyed by URL, or switch to TanStack Query.\n"
        "- How would you support POST requests? Accept an `init` object, but memoise it (or serialise it) so it doesn't re-trigger the effect on every render.\n"
        "- How would you add retries? Retry with exponential backoff for network errors and 5xx responses, never for 4xx.",
    ),
    machine(
        "react-otp-input", "One-Time Code Input", "Medium", INPUTS, ["Refs", "Keyboard handling"],
        ["react-email-otp", "react-hooks"],
        "Build the 6-box input for an email or SMS sign-in code. Typing a digit fills the box and moves focus to the next one; Backspace clears and moves back; pasting a code fills every box; non-digits are ignored; and `onComplete(code)` is called when all six digits are present.",
        [
            "Keep an array of six strings in state and an array of refs to the inputs, so you can move focus.",
            "Handle `onChange` for typing, `onKeyDown` for Backspace and the arrow keys, and `onPaste` for a whole code.",
        ],
        "Hold the digits as an array in state and the six input elements in a ref array (assigned with callback refs). On change, keep only the last digit typed, store it and focus the next box. On Backspace, clear the current box, or the previous one if the current one is already empty, and move focus back. On paste, prevent the default, strip non-digits, spread the code across the boxes and focus the last one filled. Call `onComplete` once every box has a digit. Give each box an accessible label, and the first one `autoComplete=\"one-time-code\"`.",
        r'''
        // OtpInput.tsx
        import { useRef, useState, type ClipboardEvent, type KeyboardEvent } from 'react'

        export function OtpInput({ length = 6, onComplete }: { length?: number; onComplete: (code: string) => void }) {
          const [digits, setDigits] = useState<string[]>(() => Array<string>(length).fill(''))
          const inputs = useRef<(HTMLInputElement | null)[]>([])

          function update(next: string[], focusIndex: number) {
            setDigits(next)
            inputs.current[Math.min(Math.max(focusIndex, 0), length - 1)]?.focus()
            if (next.every((d) => d !== '')) onComplete(next.join(''))
          }

          function handleChange(index: number, value: string) {
            const digit = value.replace(/\D/g, '').slice(-1)          // keep the last digit typed
            if (!digit) return
            const next = [...digits]
            next[index] = digit
            update(next, index + 1)
          }

          function handleKeyDown(index: number, event: KeyboardEvent<HTMLInputElement>) {
            if (event.key === 'Backspace') {
              event.preventDefault()
              const next = [...digits]
              const target = next[index] ? index : index - 1         // clear this box, or the previous one
              if (target < 0) return
              next[target] = ''
              update(next, target)
            } else if (event.key === 'ArrowLeft') {
              inputs.current[index - 1]?.focus()
            } else if (event.key === 'ArrowRight') {
              inputs.current[index + 1]?.focus()
            }
          }

          function handlePaste(event: ClipboardEvent<HTMLInputElement>) {
            event.preventDefault()
            const pasted = event.clipboardData.getData('text').replace(/\D/g, '').slice(0, length)
            if (!pasted) return
            update(Array.from({ length }, (_, i) => pasted[i] ?? ''), pasted.length)
          }

          return (
            <div role="group" aria-label="One-time code">
              {digits.map((digit, i) => (
                <input key={i} ref={(el) => { inputs.current[i] = el }} value={digit} inputMode="numeric"
                       autoComplete={i === 0 ? 'one-time-code' : 'off'} aria-label={`Digit ${i + 1}`}
                       onChange={(e) => handleChange(i, e.target.value)}
                       onKeyDown={(e) => handleKeyDown(i, e)} onPaste={handlePaste} />
              ))}
            </div>
          )
        }

        // OtpInput.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { expect, it, vi } from 'vitest'
        import { OtpInput } from './OtpInput'

        it('moves forward as you type, back on Backspace, and reports the full code', async () => {
          const user = userEvent.setup()
          const onComplete = vi.fn()
          render(<OtpInput onComplete={onComplete} />)
          await user.click(screen.getByLabelText('Digit 1'))
          await user.keyboard('12a345')                              // the letter is ignored
          expect(screen.getByLabelText('Digit 6')).toHaveFocus()
          await user.keyboard('{Backspace}')                         // box 6 is empty: clears box 5
          expect(screen.getByLabelText('Digit 5')).toHaveValue('')
          expect(screen.getByLabelText('Digit 5')).toHaveFocus()
          await user.keyboard('56')
          expect(onComplete).toHaveBeenCalledWith('123456')
        })

        it('fills every box from a pasted code, ignoring non-digits', async () => {
          const user = userEvent.setup()
          const onComplete = vi.fn()
          render(<OtpInput onComplete={onComplete} />)
          await user.click(screen.getByLabelText('Digit 1'))
          await user.paste('98-76 54')
          expect(onComplete).toHaveBeenCalledWith('987654')
          expect(screen.getByLabelText('Digit 4')).toHaveValue('6')
        })
        ''',
        "- Careful focus management with refs, without fighting React's state.\n"
        "- Handling every input path: typing, deleting, arrow keys, pasting and autofill.\n"
        "- Validation of input (digits only) and a clear completion callback.\n"
        "- Accessibility: a labelled group, a label per box, numeric keyboards, and `one-time-code` autofill.",
        "- Would a single input be better? Often yes: one `<input maxLength={6}>` styled to look like boxes is simpler and works perfectly with autofill and screen readers.\n"
        "- How would you submit automatically? Call the verify API in `onComplete`, disable the boxes while it runs, and clear them with an error message if the code is wrong.",
    ),
    machine(
        "react-undo-redo", "Undo and Redo with a History Hook", "Medium", LOGIC, ["useReducer", "Immutability"],
        ["react-context-reducer", "react-hooks"],
        "Write a `useHistory<T>(initial)` hook for an editor: `set(value)` records a new state, `undo()` and `redo()` move through history, and `canUndo`/`canRedo` say whether that's possible. Setting a new value after undoing discards the redo history, and the history is capped at 50 entries.",
        [
            "Keep three things: `past` (a stack), `present`, and `future` (a stack).",
            "Undo moves `present` onto `future` and pops `past`; redo does the opposite. A reducer keeps each step atomic.",
        ],
        "Represent the history as `{ past, present, future }` and implement each operation as a reducer case, so every transition is pure and testable. `set` pushes the old present onto `past`, clears `future`, and trims `past` to the limit. Undo pops from `past` and pushes the present onto `future`; redo is the mirror image. Ignore `set` calls that don't change the value, and expose stable functions so that components can pass them down.",
        r'''
        // useHistory.ts
        import { useCallback, useReducer } from 'react'

        interface History<T> { past: T[]; present: T; future: T[] }
        type Action<T> = { type: 'set'; value: T } | { type: 'undo' } | { type: 'redo' }

        const LIMIT = 50

        function historyReducer<T>(state: History<T>, action: Action<T>): History<T> {
          switch (action.type) {
            case 'set':
              if (Object.is(action.value, state.present)) return state
              return { past: [...state.past, state.present].slice(-LIMIT), present: action.value, future: [] }
            case 'undo': {
              if (state.past.length === 0) return state
              const previous = state.past[state.past.length - 1]
              return { past: state.past.slice(0, -1), present: previous, future: [state.present, ...state.future] }
            }
            case 'redo': {
              if (state.future.length === 0) return state
              const [next, ...rest] = state.future
              return { past: [...state.past, state.present], present: next, future: rest }
            }
          }
        }

        export function useHistory<T>(initial: T) {
          const [state, dispatch] = useReducer(historyReducer<T>, { past: [], present: initial, future: [] })
          const set = useCallback((value: T) => dispatch({ type: 'set', value }), [])
          const undo = useCallback(() => dispatch({ type: 'undo' }), [])
          const redo = useCallback(() => dispatch({ type: 'redo' }), [])
          return { value: state.present, set, undo, redo, canUndo: state.past.length > 0, canRedo: state.future.length > 0 }
        }

        // useHistory.test.tsx
        import { act, renderHook } from '@testing-library/react'
        import { expect, it } from 'vitest'
        import { useHistory } from './useHistory'

        it('undoes and redoes, and a new change clears the redo stack', () => {
          const { result } = renderHook(() => useHistory('a'))
          act(() => result.current.set('ab'))
          act(() => result.current.set('abc'))
          act(() => result.current.undo())
          expect(result.current.value).toBe('ab')
          act(() => result.current.redo())
          expect(result.current.value).toBe('abc')
          act(() => result.current.undo())
          act(() => result.current.set('abX'))
          expect(result.current.canRedo).toBe(false)
          act(() => result.current.undo())
          act(() => result.current.undo())
          expect(result.current.value).toBe('a')
          expect(result.current.canUndo).toBe(false)
        })

        it('caps the history and ignores no-op changes', () => {
          const { result } = renderHook(() => useHistory(0))
          for (let i = 1; i <= 60; i++) act(() => result.current.set(i))
          act(() => result.current.set(60))                                 // unchanged: not recorded
          let undos = 0
          while (result.current.canUndo) {
            act(() => result.current.undo())
            undos++
          }
          expect(undos).toBe(50)
          expect(result.current.value).toBe(10)                             // the oldest entries were dropped
        })
        ''',
        "- A clean data model (past, present, future) and pure transitions in a reducer.\n"
        "- Correct edge cases: undo at the start, redo at the end, a new edit clearing redo, a size limit.\n"
        "- Stable callbacks and a typed, generic API.\n"
        "- Awareness of memory: storing whole snapshots is simple; large documents may need patches or commands instead.",
        "- How would you group rapid keystrokes into one undo step? Debounce recording, or merge changes that happen within a short time window.\n"
        "- How would you implement undo for a large document? Store inverse operations (the command pattern) or patches (Immer can produce them) instead of full snapshots.\n"
        "- How would you add Ctrl+Z and Ctrl+Shift+Z? A keydown listener in an effect, ignoring events from inputs that have their own native undo.",
    ),
    machine(
        "react-autocomplete", "Autocomplete with Keyboard Navigation", "Hard", INPUTS, ["Combobox", "ARIA", "Keyboard"],
        ["react-state", "react-production"],
        "Build an accessible autocomplete (combobox) for choosing a product: typing filters a list of suggestions; ArrowDown and ArrowUp move a highlight (wrapping around); Enter picks the highlighted suggestion; Escape closes the list; clicking a suggestion picks it. Screen readers must know which option is highlighted.",
        [
            "Keep the input text, whether the list is open, and the active index in state; the suggestions are derived.",
            "Focus stays in the input. Use `aria-activedescendant` to point at the highlighted option's ID.",
        ],
        "Follow the ARIA combobox pattern: the input has `role=\"combobox\"`, `aria-expanded`, `aria-controls` (the listbox's ID) and `aria-activedescendant` (the highlighted option's ID), while focus always stays in the input. The listbox contains options with `aria-selected`. Derive the filtered suggestions from the text. Handle ArrowDown and ArrowUp with wrap-around, Enter to select, and Escape to close. Use `onMouseDown` with `preventDefault` on options, so clicking doesn't blur the input before the selection happens.",
        r'''
        // Autocomplete.tsx
        import { useId, useState, type KeyboardEvent } from 'react'

        export function Autocomplete({ options, onSelect, label }: { options: string[]; onSelect: (value: string) => void; label: string }) {
          const [text, setText] = useState('')
          const [open, setOpen] = useState(false)
          const [active, setActive] = useState(-1)
          const listId = useId()
          const matches = text.trim()
            ? options.filter((o) => o.toLowerCase().includes(text.trim().toLowerCase())).slice(0, 8)
            : []
          const showList = open && matches.length > 0

          function choose(value: string) {
            setText(value)
            setOpen(false)
            setActive(-1)
            onSelect(value)
          }

          function onKeyDown(event: KeyboardEvent<HTMLInputElement>) {
            if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
              event.preventDefault()
              if (!matches.length) return
              setOpen(true)
              const step = event.key === 'ArrowDown' ? 1 : -1
              setActive((i) => (i + step + matches.length) % matches.length)      // wrap around
            } else if (event.key === 'Enter' && showList && active >= 0) {
              event.preventDefault()
              choose(matches[active])
            } else if (event.key === 'Escape') {
              setOpen(false)
              setActive(-1)
            }
          }

          return (
            <div>
              <label htmlFor={`${listId}-input`}>{label}</label>
              <input id={`${listId}-input`} role="combobox" aria-autocomplete="list" aria-expanded={showList}
                     aria-controls={listId} aria-activedescendant={showList && active >= 0 ? `${listId}-${active}` : undefined}
                     value={text} onKeyDown={onKeyDown}
                     onChange={(e) => { setText(e.target.value); setOpen(true); setActive(-1) }}
                     onBlur={() => setOpen(false)} />
              {showList && (
                <ul id={listId} role="listbox">
                  {matches.map((option, i) => (
                    <li key={option} id={`${listId}-${i}`} role="option" aria-selected={i === active}
                        onMouseDown={(e) => { e.preventDefault(); choose(option) }}>
                      {option}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )
        }

        // Autocomplete.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { expect, it, vi } from 'vitest'
        import { Autocomplete } from './Autocomplete'

        const options = ['Keyboard', 'Keycap set', 'Mouse', 'Monitor']

        it('navigates with the arrow keys (wrapping) and selects with Enter', async () => {
          const user = userEvent.setup()
          const onSelect = vi.fn()
          render(<Autocomplete options={options} onSelect={onSelect} label="Product" />)
          const box = screen.getByRole('combobox', { name: 'Product' })
          await user.type(box, 'ke')
          expect(screen.getAllByRole('option')).toHaveLength(2)
          await user.keyboard('{ArrowDown}{ArrowDown}{ArrowDown}')             // 0, 1, then wraps to 0
          const highlighted = screen.getByRole('option', { selected: true })
          expect(highlighted).toHaveTextContent('Keyboard')
          expect(box).toHaveAttribute('aria-activedescendant', highlighted.id)
          await user.keyboard('{ArrowUp}{Enter}')                              // wraps back to 'Keycap set'
          expect(onSelect).toHaveBeenCalledWith('Keycap set')
          expect(box).toHaveValue('Keycap set')
          expect(screen.queryByRole('listbox')).not.toBeInTheDocument()
        })

        it('closes on Escape and selects on click', async () => {
          const user = userEvent.setup()
          const onSelect = vi.fn()
          render(<Autocomplete options={options} onSelect={onSelect} label="Product" />)
          await user.type(screen.getByRole('combobox'), 'mo')
          await user.keyboard('{Escape}')
          expect(screen.queryByRole('listbox')).not.toBeInTheDocument()
          await user.type(screen.getByRole('combobox'), 'n')                   // 'mon' reopens the list
          await user.click(screen.getByRole('option', { name: 'Monitor' }))
          expect(onSelect).toHaveBeenCalledWith('Monitor')
        })
        ''',
        "- The ARIA combobox pattern: `role`, `aria-expanded`, `aria-controls` and `aria-activedescendant`, with focus kept in the input.\n"
        "- Complete keyboard support with wrap-around, plus mouse support that doesn't lose focus.\n"
        "- Derived suggestions instead of duplicated state, and a limit on how many are shown.\n"
        "- Tests that use roles and the selected state, the way assistive technology sees the widget.",
        "- How would you fetch suggestions from a server? Combine this with the debounced-search pattern, show a loading option, and cancel stale requests.\n"
        "- How would you highlight the matching text? Split each option around the match and wrap it in `<mark>`.\n"
        "- Should you build this yourself? In production, consider a well-tested headless library (Downshift, React Aria, Headless UI) that handles many edge cases.",
    ),
    machine(
        "react-mini-store", "Build a Tiny Store with useSyncExternalStore", "Hard", STORES, ["useSyncExternalStore", "Selectors"],
        ["react-redux-store", "react-performance"],
        "Implement a minimal global store, like a simplified Zustand: `createStore(initialState)` returns `getState`, `setState` (accepting a partial object or an updater function) and `subscribe`; and a `useStore(store, selector)` hook re-renders a component only when the part of the state it selects changes.",
        [
            "The store is plain JavaScript: state, a set of listeners, and a function that notifies them on change.",
            "`useSyncExternalStore(subscribe, () => selector(getState()))` connects it to React safely, including concurrent rendering.",
        ],
        "Keep the state in a closure with a `Set` of listeners. `setState` merges a partial update (or the result of an updater function) into a *new* object and notifies the listeners only if something changed. In React, `useSyncExternalStore(store.subscribe, () => selector(store.getState()))` subscribes the component and re-renders it only when the selected value changes (compared with `Object.is`). Selectors must return stable values: return primitives or existing objects, not new arrays built on every call.",
        r'''
        // store.ts
        import { useSyncExternalStore } from 'react'

        export interface Store<T> {
          getState: () => T
          setState: (update: Partial<T> | ((state: T) => Partial<T>)) => void
          subscribe: (listener: () => void) => () => void
        }

        export function createStore<T extends object>(initial: T): Store<T> {
          let state = initial
          const listeners = new Set<() => void>()
          return {
            getState: () => state,
            setState(update) {
              const partial = typeof update === 'function' ? update(state) : update
              const next = { ...state, ...partial }
              if (Object.keys(partial).every((k) => Object.is(next[k as keyof T], state[k as keyof T]))) return
              state = next                                       // a new object: an immutable update
              listeners.forEach((listener) => listener())
            },
            subscribe(listener) {
              listeners.add(listener)
              return () => { listeners.delete(listener) }
            },
          }
        }

        export function useStore<T, S>(store: Store<T>, selector: (state: T) => S): S {
          return useSyncExternalStore(store.subscribe, () => selector(store.getState()))
        }

        // store.test.tsx
        import { act, render, screen } from '@testing-library/react'
        import { expect, it } from 'vitest'
        import { createStore, useStore } from './store'

        it('notifies subscribers only on real changes', () => {
          const store = createStore({ count: 0, user: 'ada' })
          let calls = 0
          const unsubscribe = store.subscribe(() => calls++)
          store.setState((s) => ({ count: s.count + 1 }))
          store.setState({ user: 'ada' })                          // unchanged: no notification
          expect(store.getState()).toEqual({ count: 1, user: 'ada' })
          expect(calls).toBe(1)
          unsubscribe()
          store.setState({ count: 5 })
          expect(calls).toBe(1)
        })

        it('re-renders a component only when its selected slice changes', () => {
          const store = createStore({ count: 0, user: 'ada' })
          const renders = { count: 0, user: 0 }
          function Count() {
            renders.count++
            return <p>Count: {useStore(store, (s) => s.count)}</p>
          }
          function User() {
            renders.user++
            return <p>User: {useStore(store, (s) => s.user)}</p>
          }
          render(<><Count /><User /></>)
          act(() => store.setState((s) => ({ count: s.count + 1 })))
          expect(screen.getByText('Count: 1')).toBeInTheDocument()
          expect(renders).toEqual({ count: 2, user: 1 })           // User didn't re-render
          act(() => store.setState({ user: 'grace' }))
          expect(screen.getByText('User: grace')).toBeInTheDocument()
          expect(renders).toEqual({ count: 2, user: 2 })
        })
        ''',
        "- Understanding of the publish/subscribe model behind every store library.\n"
        "- Correct use of `useSyncExternalStore`, which avoids tearing in concurrent rendering, rather than a hand-rolled `useEffect` subscription.\n"
        "- Immutable updates, change detection and selector-based re-rendering.\n"
        "- Awareness of the pitfall: selectors that return new objects each time cause endless or wasted re-renders.",
        "- How would you let a selector return an object such as `{ a, b }` safely? Memoise it, or compare with a shallow-equality function (Zustand's `useShallow`).\n"
        "- How would you add middleware such as logging or persistence? Wrap `setState` before notifying listeners.\n"
        "- How would you support server rendering? Pass a third `getServerSnapshot` argument to `useSyncExternalStore`, and create one store per request.",
    ),
]
