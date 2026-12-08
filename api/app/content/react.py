"""Tutorial content for React from Basics to Advanced.

Code samples that span several files mark each file with a `// path` comment line.
"""

from app.content._build import lesson, question, section

CONTENT = {
    # ------------------------------------------------------------------ React fundamentals
    "react-setup": lesson(
        "React builds user interfaces from components: functions that return JSX describing what to show. When data changes, React runs the components again and updates only the parts of the page that changed. Vite gives you a fast development server and a production build with one command.",
        [
            section(
                "Create a project with Vite",
                "Vite scaffolds a React + TypeScript project, serves it with instant hot reload while you edit, and bundles it for production. The important files are `index.html` (with an empty `<div id=\"root\">`), `src/main.tsx` (which mounts the app) and `src/App.tsx` (your first component).",
                r'''
                npm create vite@latest my-store -- --template react-ts
                cd my-store
                npm install
                npm run dev          # http://localhost:5173, reloads as you save
                npm run build        # type-check and bundle into dist/
                ''',
                "shell",
            ),
            section(
                "JSX and the entry point",
                "JSX looks like HTML but is JavaScript. Write `className` instead of `class`, embed any expression in `{}`, close every tag, and return a single root element (or a fragment, `<>...</>`). It compiles to function calls that build a description of the UI.\n\n"
                "`createRoot(...).render(<App />)` hands that description to React DOM. `StrictMode` runs extra checks in development, such as rendering components twice, to surface bugs early.",
                r'''
                // src/main.tsx
                import { StrictMode } from 'react'
                import { createRoot } from 'react-dom/client'
                import App from './App'

                createRoot(document.getElementById('root')!).render(
                  <StrictMode>
                    <App />
                  </StrictMode>,
                )

                // src/App.tsx
                export default function App() {
                  const storeName = 'Build and Learn Store'
                  const openedIn = 2024
                  return (
                    <>
                      <h1 className="title">{storeName}</h1>
                      <p>Open since {openedIn}. {2 + 3} new products this week.</p>
                    </>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Your first component",
                "A component is a function whose name starts with a capital letter and returns JSX. Data comes in through *props*, which you type with an interface. React escapes every value you put in `{}`, so text from users can't inject HTML into the page.",
                r'''
                // ProductCard.tsx
                interface Product {
                  id: number
                  name: string
                  priceCents: number
                  stock: number
                }

                function formatPrice(cents: number): string {
                  return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(cents / 100)
                }

                export function ProductCard({ product }: { product: Product }) {
                  return (
                    <article className="card">
                      <h2>{product.name}</h2>
                      <p>{formatPrice(product.priceCents)}</p>
                      {product.stock > 0 ? <span className="badge">In stock</span> : <span className="badge muted">Sold out</span>}
                    </article>
                  )
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Components are functions that return JSX; their names start with a capital letter.",
            "JSX embeds JavaScript expressions in `{}`; use `className` and close every tag.",
            "`createRoot(...).render(<App />)` mounts the app; `StrictMode` surfaces bugs in development.",
            "React escapes values in `{}`, which protects against injected HTML.",
        ],
        r'''
        // App.tsx
        interface Product { id: number; name: string; priceCents: number; stock: number }

        const PRODUCTS: Product[] = [
          { id: 1, name: 'Mechanical keyboard', priceCents: 8999, stock: 4 },
          { id: 2, name: 'USB-C hub', priceCents: 3450, stock: 0 },
        ]

        const formatPrice = (cents: number) =>
          new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(cents / 100)

        export function ProductCard({ product }: { product: Product }) {
          const inStock = product.stock > 0
          return (
            <article className="card" aria-label={product.name}>
              <h2>{product.name}</h2>
              <p>{formatPrice(product.priceCents)}</p>
              <span className={inStock ? 'badge' : 'badge muted'}>{inStock ? 'In stock' : 'Sold out'}</span>
            </article>
          )
        }

        export default function App() {
          return (
            <main>
              <h1>Build and Learn Store</h1>
              <ProductCard product={PRODUCTS[0]} />
              <ProductCard product={PRODUCTS[1]} />
            </main>
          )
        }

        // App.test.tsx  (run with: npx vitest; the Testing lesson explains the set-up)
        import { render, screen } from '@testing-library/react'
        import { expect, it } from 'vitest'
        import App from './App'

        it('shows prices and stock badges', () => {
          render(<App />)
          expect(screen.getByText('$89.99')).toBeInTheDocument()
          expect(screen.getByText('Sold out')).toBeInTheDocument()
        })
        ''',
        [
            question("In JSX, how do you set an element's CSS class?", ["`class=\"card\"`", "`className=\"card\"`", "`css=\"card\"`", "`styleClass=\"card\"`"], 1,
                     "JSX compiles to JavaScript, where `class` is a reserved word, so React uses the DOM property name `className`."),
            question("Why must component names start with a capital letter?",
                     ["It's only a style convention", "JSX treats lowercase tags as HTML elements and capitalised tags as components", "TypeScript requires it", "Vite needs it to find files"], 1,
                     "`<card />` would create an unknown HTML element; `<Card />` calls your component."),
            question("A user's name is `<img src=x onerror=alert(1)>`. What does `<p>{name}</p>` render?",
                     ["An image that runs the script", "The text exactly as typed, escaped", "Nothing", "A React error"], 1,
                     "React escapes strings in `{}`, so they appear as text rather than being parsed as HTML."),
        ],
        "tsx",
    ),
    "react-components": lesson(
        "Real interfaces are trees of small components. Props pass data down, `children` lets a component wrap other content, `map` renders lists (each item needs a stable `key`), and ordinary JavaScript conditionals decide what to show.",
        [
            section(
                "Props and children",
                "Props are a component's inputs, and they're read-only: a component never changes its own props. Destructure them with types and default values. The special `children` prop holds whatever you nest inside the tag, which makes layout components such as cards, modals and page shells reusable.",
                r'''
                import type { ReactNode } from 'react'

                interface CardProps {
                  title: string
                  footer?: ReactNode
                  children: ReactNode
                }

                export function Card({ title, footer, children }: CardProps) {
                  return (
                    <section className="card">
                      <h2>{title}</h2>
                      <div className="card-body">{children}</div>
                      {footer && <footer>{footer}</footer>}
                    </section>
                  )
                }

                export function OrderSummary() {
                  return (
                    <Card title="Order summary" footer={<button>Checkout</button>}>
                      <p>3 items</p>
                      <p>Total: $42.00</p>
                    </Card>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Lists and keys",
                "Render an array with `map`, returning one element per item. Give each element a `key` that is stable and unique among its siblings, usually the item's database ID. Keys let React match items between renders. Using the array index as the key breaks when items are inserted, removed or reordered: state and focus end up attached to the wrong row.",
                r'''
                interface Product { id: string; name: string; priceCents: number; onSale: boolean }

                export function ProductList({ products }: { products: Product[] }) {
                  if (products.length === 0) {
                    return <p className="empty">No products match your filters.</p>
                  }
                  return (
                    <ul className="grid">
                      {products.map((product) => (
                        <li key={product.id} className={product.onSale ? 'sale' : undefined}>
                          {product.name}: ${(product.priceCents / 100).toFixed(2)}
                          {product.onSale && <strong> On sale</strong>}
                        </li>
                      ))}
                    </ul>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Conditional rendering and composition",
                "Choose what to render with an early `return`, the ternary `a ? b : c`, or `condition && <X />`. Beware `count && <X />` when `count` is 0: React renders the 0. Write `count > 0 && ...` instead. Passing elements and components as props (composition) covers almost every case where other frameworks use inheritance.",
                r'''
                export function StockBadge({ stock }: { stock: number }) {
                  if (stock === 0) return <span className="badge muted">Sold out</span>
                  return <span className="badge">{stock < 5 ? `Only ${stock} left` : 'In stock'}</span>
                }

                export function CartIcon({ count }: { count: number }) {
                  return (
                    <button aria-label={`Cart with ${count} items`}>
                      Cart
                      {count > 0 && <span className="count">{count}</span>}  {/* not {count && ...}: 0 would render */}
                    </button>
                  )
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Props are read-only inputs; `children` holds nested content for wrapper components.",
            "Render lists with `map` and give each item a stable, unique `key`, not the array index.",
            "Use early returns, ternaries or `&&` for conditions, and avoid `0 && ...`.",
            "Prefer composition (passing elements and components as props) to inheritance.",
        ],
        r'''
        // ProductGrid.tsx
        import type { ReactNode } from 'react'

        export interface Product { id: string; name: string; priceCents: number; stock: number }

        export function Card({ title, children }: { title: string; children: ReactNode }) {
          return (
            <article className="card">
              <h2>{title}</h2>
              {children}
            </article>
          )
        }

        const price = (cents: number) => `$${(cents / 100).toFixed(2)}`

        export function ProductGrid({ products }: { products: Product[] }) {
          if (products.length === 0) return <p role="status">No products yet.</p>
          return (
            <div className="grid">
              {products.map((p) => (
                <Card key={p.id} title={p.name}>
                  <p>{price(p.priceCents)}</p>
                  {p.stock === 0 ? <span>Sold out</span> : p.stock < 5 && <span>Only {p.stock} left</span>}
                </Card>
              ))}
            </div>
          )
        }

        // ProductGrid.test.tsx
        import { render, screen } from '@testing-library/react'
        import { expect, it } from 'vitest'
        import { ProductGrid } from './ProductGrid'

        it('renders cards, stock hints and an empty state', () => {
          const { rerender } = render(
            <ProductGrid
              products={[
                { id: 'a', name: 'Keyboard', priceCents: 8999, stock: 2 },
                { id: 'b', name: 'Mouse', priceCents: 2500, stock: 0 },
              ]}
            />,
          )
          expect(screen.getAllByRole('article')).toHaveLength(2)
          expect(screen.getByText('Only 2 left')).toBeInTheDocument()
          expect(screen.getByText('Sold out')).toBeInTheDocument()
          rerender(<ProductGrid products={[]} />)
          expect(screen.getByRole('status')).toHaveTextContent('No products yet.')
        })
        ''',
        [
            question("What's the best `key` for items rendered from a list of products?",
                     ["The array index", "The product's unique ID", "`Math.random()`", "The product's name, even if names repeat"], 1,
                     "A stable, unique ID lets React match each item between renders; indexes and random values change."),
            question("With `count = 0`, what does `{count && <Badge />}` render?", ["Nothing", "The badge", "The number 0", "An error"], 2,
                     "`0 && ...` evaluates to 0, and React renders numbers. Use `count > 0 && <Badge />`."),
            question("Where does the content between `<Card>` and `</Card>` arrive inside Card?",
                     ["In `props.content`", "In `props.children`", "In `this.slot`", "It's ignored"], 1,
                     "Nested JSX is passed as the `children` prop."),
        ],
        "tsx",
    ),
    "react-state": lesson(
        "State is data a component remembers between renders. Calling a state setter schedules a re-render with the new value. Events update state, controlled inputs keep form fields in sync with it, and state that several components need lives in their closest common parent.",
        [
            section(
                "useState and events",
                "`const [value, setValue] = useState(initial)` gives you the current value and a setter. Never change state directly; call the setter. When the next value depends on the previous one, pass an updater function, `setCount((c) => c + 1)`, because React batches updates and `count` inside the handler is a snapshot from this render.",
                r'''
                import { useState } from 'react'

                export function QuantityPicker({ max }: { max: number }) {
                  const [quantity, setQuantity] = useState(1)

                  return (
                    <div className="picker">
                      <button onClick={() => setQuantity((q) => Math.max(1, q - 1))} aria-label="Decrease">−</button>
                      <output aria-live="polite">{quantity}</output>
                      <button onClick={() => setQuantity((q) => Math.min(max, q + 1))} aria-label="Increase" disabled={quantity >= max}>
                        +
                      </button>
                    </div>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Objects, arrays and immutability",
                "React decides whether something changed by comparing references, so replace objects and arrays instead of mutating them. Spread to copy and change (`{ ...item, qty }`), use `map` to update one element and `filter` to remove one. A function whose name starts with `use` and calls hooks is a custom hook; you'll write more in a later lesson.",
                r'''
                import { useState } from 'react'

                interface Item { id: string; name: string; qty: number }

                export function useCartItems() {
                  const [items, setItems] = useState<Item[]>([])

                  const add = (item: Item) => setItems((current) => [...current, item])
                  const setQty = (id: string, qty: number) =>
                    setItems((current) => current.map((it) => (it.id === id ? { ...it, qty } : it)))
                  const remove = (id: string) => setItems((current) => current.filter((it) => it.id !== id))
                  // Wrong: current.push(item) or it.qty = qty mutate state, and React may not re-render.

                  return { items, add, setQty, remove }
                }
                ''',
                "tsx",
            ),
            section(
                "Controlled forms and lifting state up",
                "A controlled input takes its `value` from state and reports changes through `onChange`, so React state is the single source of truth. When two siblings need the same state, such as a search box and the list it filters, move the state up to their parent and pass it down along with a setter. Values you can compute from state (like the filtered list) should be calculated during render, not stored separately.",
                r'''
                import { useState } from 'react'

                const PRODUCTS = ['Keyboard', 'Mouse', 'Monitor', 'Webcam']

                function SearchBox({ query, onQueryChange }: { query: string; onQueryChange: (q: string) => void }) {
                  return (
                    <input
                      type="search"
                      value={query}
                      onChange={(event) => onQueryChange(event.target.value)}
                      aria-label="Search products"
                    />
                  )
                }

                export function Catalog() {
                  const [query, setQuery] = useState('')                 // lifted up: both children depend on it
                  const visible = PRODUCTS.filter((name) => name.toLowerCase().includes(query.toLowerCase()))
                  // ^ derived during render: don't keep a second copy in state

                  return (
                    <form onSubmit={(event) => event.preventDefault()}>
                      <SearchBox query={query} onQueryChange={setQuery} />
                      <ul>{visible.map((name) => <li key={name}>{name}</li>)}</ul>
                    </form>
                  )
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Calling a state setter schedules a re-render; use the updater form when the next value depends on the last.",
            "Never mutate state: copy objects and arrays with spread, `map` and `filter`.",
            "Controlled inputs make React state the single source of truth for a form.",
            "Lift shared state to the closest common parent, and derive values instead of duplicating state.",
        ],
        r'''
        // Catalog.tsx
        import { useState } from 'react'

        const PRODUCTS = [
          { id: 'kb', name: 'Keyboard', stock: 3 },
          { id: 'ms', name: 'Mouse', stock: 10 },
          { id: 'mn', name: 'Monitor', stock: 1 },
        ]

        export function QuantityPicker({ label, max }: { label: string; max: number }) {
          const [qty, setQty] = useState(1)
          return (
            <span>
              <button type="button" aria-label={`Decrease ${label}`} onClick={() => setQty((q) => Math.max(1, q - 1))}>−</button>
              <output aria-label={`Quantity of ${label}`}>{qty}</output>
              <button type="button" aria-label={`Increase ${label}`} disabled={qty >= max}
                      onClick={() => setQty((q) => Math.min(max, q + 1))}>+</button>
            </span>
          )
        }

        export function Catalog() {
          const [query, setQuery] = useState('')
          const visible = PRODUCTS.filter((p) => p.name.toLowerCase().includes(query.trim().toLowerCase()))
          return (
            <section>
              <input aria-label="Search products" value={query} onChange={(e) => setQuery(e.target.value)} />
              {visible.length === 0 && <p>No matches.</p>}
              <ul>
                {visible.map((p) => (
                  <li key={p.id}>
                    {p.name} <QuantityPicker label={p.name} max={p.stock} />
                  </li>
                ))}
              </ul>
            </section>
          )
        }

        // Catalog.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { expect, it } from 'vitest'
        import { Catalog } from './Catalog'

        it('filters as you type and caps quantity at the stock level', async () => {
          const user = userEvent.setup()
          render(<Catalog />)
          const search = screen.getByLabelText('Search products')

          await user.type(search, 'mo')
          expect(screen.getAllByRole('listitem')).toHaveLength(2)            // Mouse and Monitor
          expect(screen.getByLabelText('Increase Monitor')).toBeDisabled()   // only 1 in stock

          await user.clear(search)
          await user.type(search, 'key')
          await user.click(screen.getByLabelText('Increase Keyboard'))
          await user.click(screen.getByLabelText('Increase Keyboard'))
          expect(screen.getByLabelText('Quantity of Keyboard')).toHaveTextContent('3')
          expect(screen.getByLabelText('Increase Keyboard')).toBeDisabled()

          await user.clear(search)
          await user.type(search, 'zzz')
          expect(screen.getByText('No matches.')).toBeInTheDocument()
        })
        ''',
        [
            question("`count` is 0. A click handler calls `setCount(count + 1)` three times. What is `count` after the re-render?",
                     ["0", "1", "2", "3"], 1,
                     "Each call uses the same snapshot (0), so all three set 1. `setCount((c) => c + 1)` three times would give 3."),
            question("Which update correctly changes the quantity of one cart item in state?",
                     ["`item.qty = 2; setItems(items)`", "`setItems(items.map((it) => (it.id === id ? { ...it, qty: 2 } : it)))`", "`items[0].qty++`", "`setItems(items.push(item))`"], 1,
                     "It builds a new array with a new object for the changed item, so React sees the change."),
            question("A search box and a results list both need the search text. Where should that state live?",
                     ["In the search box only", "In their closest common parent, passed down as props", "In a global variable", "Duplicated in both"], 1,
                     "Lifting state up keeps a single source of truth that both children can read."),
        ],
        "tsx",
    ),
    # ------------------------------------------------------------------ Hooks in depth
    "react-effects": lesson(
        "Rendering must be pure: given the same props and state, a component returns the same JSX and changes nothing outside itself. Effects run after React updates the screen, to synchronise with things outside React, such as the network, timers, subscriptions and the browser. Every effect that starts something should clean it up.",
        [
            section(
                "How effects run",
                "`useEffect(fn, deps)` runs `fn` after the render is committed, and again whenever a dependency changes. The function it returns is the *cleanup*, which runs before the next effect and when the component unmounts. In development, StrictMode mounts each component twice to prove your cleanup works.\n\n"
                "Many things don't need an effect at all: compute derived values during render, and respond to user actions in event handlers.",
                r'''
                import { useEffect, useState } from 'react'

                export function OnlineBanner() {
                  const [online, setOnline] = useState(() => navigator.onLine)

                  useEffect(() => {
                    const update = () => setOnline(navigator.onLine)
                    window.addEventListener('online', update)
                    window.addEventListener('offline', update)
                    return () => {                                  // cleanup: unsubscribe
                      window.removeEventListener('online', update)
                      window.removeEventListener('offline', update)
                    }
                  }, [])                                            // [] = subscribe once, after the first render

                  return online ? null : <p role="alert">You're offline. Changes will sync when you reconnect.</p>
                }
                ''',
                "tsx",
            ),
            section(
                "Fetch data without race conditions",
                "When an effect fetches data, a slow earlier response can arrive after a newer one and overwrite it. Abort the previous request in the cleanup with an `AbortController`, and model loading, error and success explicitly with a discriminated union. In real apps, a data library such as TanStack Query (covered later) also handles caching and retries.",
                r'''
                import { useEffect, useState } from 'react'

                interface Product { id: string; name: string }
                type State =
                  | { status: 'loading' }
                  | { status: 'error'; message: string }
                  | { status: 'success'; products: Product[] }

                export function ProductsByCategory({ category }: { category: string }) {
                  const [state, setState] = useState<State>({ status: 'loading' })

                  useEffect(() => {
                    const controller = new AbortController()
                    setState({ status: 'loading' })
                    fetch(`/api/products?category=${encodeURIComponent(category)}`, { signal: controller.signal })
                      .then((response) => {
                        if (!response.ok) throw new Error(`Request failed (${response.status})`)
                        return response.json() as Promise<Product[]>
                      })
                      .then((products) => setState({ status: 'success', products }))
                      .catch((error: unknown) => {
                        if (controller.signal.aborted) return          // superseded or unmounted: ignore
                        setState({ status: 'error', message: error instanceof Error ? error.message : 'Unknown error' })
                      })
                    return () => controller.abort()                   // cancel when the category changes or on unmount
                  }, [category])

                  if (state.status === 'loading') return <p>Loading…</p>
                  if (state.status === 'error') return <p role="alert">{state.message}</p>
                  return <ul>{state.products.map((p) => <li key={p.id}>{p.name}</li>)}</ul>
                }
                ''',
                "tsx",
            ),
            section(
                "Timers and dependencies",
                "List every reactive value an effect uses in its dependency array; the `react-hooks/exhaustive-deps` lint rule checks this for you. If a dependency changes on every render (an object or function created during render), the effect re-runs every time, so move it inside the effect or memoise it. Always clear timers and intervals in the cleanup.",
                r'''
                import { useEffect, useState } from 'react'

                export function ResendTimer({ seconds, onResend }: { seconds: number; onResend: () => void }) {
                  const [left, setLeft] = useState(seconds)

                  useEffect(() => {
                    if (left === 0) return
                    const id = setTimeout(() => setLeft((s) => s - 1), 1000)
                    return () => clearTimeout(id)                   // no stray timers after unmount
                  }, [left])

                  return left > 0
                    ? <p>You can resend the code in {left}s</p>
                    : <button onClick={() => { onResend(); setLeft(seconds) }}>Resend code</button>
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Keep rendering pure; use effects only to synchronise with systems outside React.",
            "Return a cleanup function from every effect that subscribes, starts a timer or makes a request.",
            "List every value the effect reads in its dependency array.",
            "Abort superseded requests with `AbortController` to avoid race conditions.",
            "Derive values during render and handle user actions in event handlers, not in effects.",
        ],
        r'''
        // Products.tsx
        import { useEffect, useState } from 'react'

        interface Product { id: string; name: string }
        type State =
          | { status: 'loading' }
          | { status: 'error'; message: string }
          | { status: 'success'; products: Product[] }

        export function ProductsByCategory({ category }: { category: string }) {
          const [state, setState] = useState<State>({ status: 'loading' })

          useEffect(() => {
            const controller = new AbortController()
            setState({ status: 'loading' })
            fetch(`/api/products?category=${encodeURIComponent(category)}`, { signal: controller.signal })
              .then((response) => {
                if (!response.ok) throw new Error(`Request failed (${response.status})`)
                return response.json() as Promise<Product[]>
              })
              .then((products) => setState({ status: 'success', products }))
              .catch((error: unknown) => {
                if (controller.signal.aborted) return
                setState({ status: 'error', message: error instanceof Error ? error.message : 'Unknown error' })
              })
            return () => controller.abort()
          }, [category])

          if (state.status === 'loading') return <p>Loading…</p>
          if (state.status === 'error') return <p role="alert">{state.message}</p>
          return <ul>{state.products.map((p) => <li key={p.id}>{p.name}</li>)}</ul>
        }

        // Products.test.tsx
        import { render, screen } from '@testing-library/react'
        import { afterEach, expect, it, vi } from 'vitest'
        import { ProductsByCategory } from './Products'

        afterEach(() => vi.unstubAllGlobals())
        const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status })

        it('shows the latest category even if an older request finishes last', async () => {
          let finishSlowRequest: (response: Response) => void = () => {}
          vi.stubGlobal('fetch', vi.fn((url: string, init?: RequestInit) => {
            if (url.includes('books')) {
              return new Promise<Response>((resolve, reject) => {
                finishSlowRequest = resolve
                init?.signal?.addEventListener('abort', () => reject(new DOMException('Aborted', 'AbortError')))
              })
            }
            return Promise.resolve(json([{ id: '1', name: 'Keyboard' }]))
          }))

          const { rerender } = render(<ProductsByCategory category="books" />)
          rerender(<ProductsByCategory category="tech" />)       // the books request is aborted
          expect(await screen.findByText('Keyboard')).toBeInTheDocument()
          finishSlowRequest(json([{ id: '2', name: 'Old book' }]))
          await new Promise((resolve) => setTimeout(resolve, 10))
          expect(screen.queryByText('Old book')).not.toBeInTheDocument()
        })

        it('shows an error message when the request fails', async () => {
          vi.stubGlobal('fetch', vi.fn(() => Promise.resolve(json({ detail: 'boom' }, 500))))
          render(<ProductsByCategory category="tech" />)
          expect(await screen.findByRole('alert')).toHaveTextContent('Request failed (500)')
        })
        ''',
        [
            question("When does an effect's cleanup function run?",
                     ["Never", "Before the effect runs again and when the component unmounts", "Only on page reload", "Before every render, even without changes"], 1,
                     "Cleanup undoes the previous effect: before re-running with new dependencies, and on unmount."),
            question("What does an empty dependency array, `useEffect(fn, [])`, mean?",
                     ["Run after every render", "Run once after the first render (plus cleanup on unmount)", "Never run", "Run before rendering"], 1,
                     "With no dependencies, nothing can change, so the effect runs once after mounting."),
            question("You need `fullName` from `firstName` and `lastName` in state. What's best?",
                     ["An effect that sets a `fullName` state", "Compute it during render: `const fullName = first + ' ' + last`", "A ref", "A global variable"], 1,
                     "Derived values belong in render; an extra state plus an effect adds a render and room for bugs."),
        ],
        "tsx",
    ),
    "react-hooks": lesson(
        "Beyond state and effects, React has hooks for remembering values without re-rendering (`useRef`) and for caching expensive calculations (`useMemo`) and functions (`useCallback`). Custom hooks package stateful logic so that many components can reuse it.",
        [
            section(
                "Refs: values and DOM nodes",
                "`useRef(initial)` returns a box, `{ current }`, that survives re-renders, and changing it doesn't trigger one. Use refs for DOM nodes (to focus, measure or scroll), for timer IDs, and for the latest value of something an effect reads. Don't read or write `ref.current` during rendering; do it in effects and event handlers.",
                r'''
                import { useEffect, useRef } from 'react'

                export function SearchField() {
                  const inputRef = useRef<HTMLInputElement>(null)

                  useEffect(() => {
                    inputRef.current?.focus()              // the input exists in the DOM by now
                  }, [])

                  return <input ref={inputRef} type="search" aria-label="Search" />
                }
                ''',
                "tsx",
            ),
            section(
                "useMemo and useCallback",
                "`useMemo(() => compute(a, b), [a, b])` reuses the previous result until a dependency changes. `useCallback(fn, deps)` does the same for a function, so a memoised child (`memo`) receives the same function and can skip re-rendering. Both are optimisations: measure first. The React Compiler can add this memoisation automatically.",
                r'''
                import { memo, useCallback, useMemo, useState } from 'react'

                interface Product { id: string; name: string; priceCents: number }

                const Row = memo(function Row({ product, onAdd }: { product: Product; onAdd: (id: string) => void }) {
                  return <li>{product.name} <button onClick={() => onAdd(product.id)}>Add</button></li>
                })

                export function ProductTable({ products, onAdd }: { products: Product[]; onAdd: (id: string) => void }) {
                  const [descending, setDescending] = useState(false)
                  const sorted = useMemo(
                    () => [...products].sort((a, b) => (descending ? b.priceCents - a.priceCents : a.priceCents - b.priceCents)),
                    [products, descending],                       // re-sort only when these change
                  )
                  const handleAdd = useCallback((id: string) => onAdd(id), [onAdd])   // stable for the memoised rows

                  return (
                    <>
                      <button onClick={() => setDescending((d) => !d)}>Sort by price</button>
                      <ul>{sorted.map((p) => <Row key={p.id} product={p} onAdd={handleAdd} />)}</ul>
                    </>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Custom hooks",
                "A custom hook is a function whose name starts with `use` and that calls other hooks. Each component that calls it gets its own, independent state. Extract one when the same stateful logic appears in several places: debouncing, local storage, media queries, data fetching.",
                r'''
                import { useEffect, useState } from 'react'

                export function useDebouncedValue<T>(value: T, delayMs = 300): T {
                  const [debounced, setDebounced] = useState(value)
                  useEffect(() => {
                    const id = setTimeout(() => setDebounced(value), delayMs)
                    return () => clearTimeout(id)                 // a new keystroke cancels the pending update
                  }, [value, delayMs])
                  return debounced
                }

                export function useLocalStorage<T>(key: string, initial: T) {
                  const [value, setValue] = useState<T>(() => {
                    const saved = localStorage.getItem(key)       // read once, lazily
                    return saved !== null ? (JSON.parse(saved) as T) : initial
                  })
                  useEffect(() => {
                    localStorage.setItem(key, JSON.stringify(value))
                  }, [key, value])
                  return [value, setValue] as const
                }
                ''',
                "tsx",
            ),
        ],
        [
            "`useRef` holds DOM nodes and mutable values without causing re-renders.",
            "`useMemo` caches calculations and `useCallback` caches functions; measure before optimising.",
            "`memo` only helps when the props it receives are stable.",
            "Custom hooks start with `use`, call other hooks, and give each caller independent state.",
        ],
        r'''
        // hooks.ts
        import { useEffect, useState } from 'react'

        export function useDebouncedValue<T>(value: T, delayMs = 300): T {
          const [debounced, setDebounced] = useState(value)
          useEffect(() => {
            const id = setTimeout(() => setDebounced(value), delayMs)
            return () => clearTimeout(id)
          }, [value, delayMs])
          return debounced
        }

        export function useLocalStorage<T>(key: string, initial: T) {
          const [value, setValue] = useState<T>(() => {
            const saved = localStorage.getItem(key)
            return saved !== null ? (JSON.parse(saved) as T) : initial
          })
          useEffect(() => {
            localStorage.setItem(key, JSON.stringify(value))
          }, [key, value])
          return [value, setValue] as const
        }

        // hooks.test.tsx
        import { act, renderHook } from '@testing-library/react'
        import { afterEach, beforeEach, expect, it, vi } from 'vitest'
        import { useDebouncedValue, useLocalStorage } from './hooks'

        beforeEach(() => {
          vi.useFakeTimers()
          localStorage.clear()
        })
        afterEach(() => vi.useRealTimers())

        it('only passes on the last value after the delay', () => {
          const { result, rerender } = renderHook(({ value }) => useDebouncedValue(value, 300), {
            initialProps: { value: 'p' },
          })
          rerender({ value: 'py' })
          rerender({ value: 'pyt' })
          expect(result.current).toBe('p')                 // still the old value
          act(() => { vi.advanceTimersByTime(300) })
          expect(result.current).toBe('pyt')               // only the last value arrives
        })

        it('remembers values in localStorage', () => {
          const first = renderHook(() => useLocalStorage('theme', 'light'))
          act(() => first.result.current[1]('dark'))
          first.unmount()
          const second = renderHook(() => useLocalStorage('theme', 'light'))
          expect(second.result.current[0]).toBe('dark')
        })
        ''',
        [
            question("What happens when you change `ref.current`?",
                     ["The component re-renders", "Nothing visible: the value is stored but no re-render happens", "React throws an error", "All children unmount"], 1,
                     "Refs are mutable boxes outside the render cycle, which is exactly why they don't trigger renders."),
            question("Why might `memo(Row)` still re-render every time its parent renders?",
                     ["memo never works", "The parent passes a new function or object prop on each render", "Rows can't be memoised", "Keys are missing"], 1,
                     "memo compares props by reference; a new inline function is a new reference every render, unless it's wrapped in `useCallback`."),
            question("Two components call the same custom hook `useCounter()`. Do they share the count?",
                     ["Yes, always", "No, each call has its own independent state", "Only inside StrictMode", "Only if they're siblings"], 1,
                     "Hooks share logic, not state. To share state, lift it up or use context or a store."),
        ],
        "tsx",
    ),
    "react-context-reducer": lesson(
        "When state updates get complex, a reducer puts every transition in one pure function that's easy to test. Context passes values deep into the tree without threading props through every level. Together they make a small, app-wide store with no extra libraries.",
        [
            section(
                "useReducer",
                "A reducer takes the current state and an action and returns the next state, with no side effects. Components `dispatch` actions that describe *what happened*; the reducer decides how the state changes. A discriminated union types the actions precisely, and TypeScript checks that every case returns a state.",
                r'''
                // cartReducer.ts
                export interface CartLine { id: string; name: string; priceCents: number; qty: number }
                export interface CartState { lines: CartLine[] }

                export type CartAction =
                  | { type: 'added'; item: Omit<CartLine, 'qty'> }
                  | { type: 'quantityChanged'; id: string; qty: number }
                  | { type: 'removed'; id: string }
                  | { type: 'cleared' }

                export function cartReducer(state: CartState, action: CartAction): CartState {
                  switch (action.type) {
                    case 'added': {
                      const existing = state.lines.find((l) => l.id === action.item.id)
                      return existing
                        ? { lines: state.lines.map((l) => (l.id === action.item.id ? { ...l, qty: l.qty + 1 } : l)) }
                        : { lines: [...state.lines, { ...action.item, qty: 1 }] }
                    }
                    case 'quantityChanged':
                      return action.qty <= 0
                        ? { lines: state.lines.filter((l) => l.id !== action.id) }
                        : { lines: state.lines.map((l) => (l.id === action.id ? { ...l, qty: action.qty } : l)) }
                    case 'removed':
                      return { lines: state.lines.filter((l) => l.id !== action.id) }
                    case 'cleared':
                      return { lines: [] }
                  }
                }
                ''',
                "tsx",
            ),
            section(
                "Context",
                "Create a context, provide a value near the top of the tree, and read it anywhere below with `useContext` (or React 19's `use`). Wrap it in a custom hook that throws a helpful error when it's used outside the provider. Since React 19 you can render `<CartContext value={...}>` directly as the provider.",
                r'''
                // CartContext.tsx
                import { createContext, useContext, useMemo, useReducer, type Dispatch, type ReactNode } from 'react'
                import { cartReducer, type CartAction, type CartState } from './cartReducer'

                interface CartContextValue { state: CartState; dispatch: Dispatch<CartAction>; count: number; totalCents: number }

                const CartContext = createContext<CartContextValue | null>(null)

                export function CartProvider({ children }: { children: ReactNode }) {
                  const [state, dispatch] = useReducer(cartReducer, { lines: [] })
                  const value = useMemo(() => ({
                    state,
                    dispatch,
                    count: state.lines.reduce((n, l) => n + l.qty, 0),
                    totalCents: state.lines.reduce((sum, l) => sum + l.qty * l.priceCents, 0),
                  }), [state])
                  return <CartContext value={value}>{children}</CartContext>
                }

                export function useCart(): CartContextValue {
                  const context = useContext(CartContext)
                  if (!context) throw new Error('useCart must be used inside <CartProvider>')
                  return context
                }
                ''',
                "tsx",
            ),
            section(
                "Using the store, and its limits",
                "Any component under the provider can read and update the cart. Every component that reads the context re-renders when its value changes, which is fine for small apps. For large apps with frequent updates, split the context (state and dispatch separately) or use a store library with selectors, such as Redux Toolkit or Zustand, covered in the next module.",
                r'''
                // CartWidgets.tsx
                import { useCart } from './CartContext'

                export function CartBadge() {
                  const { count } = useCart()
                  return <a href="/cart" aria-label={`Cart, ${count} items`}>Cart ({count})</a>
                }

                export function AddToCartButton({ id, name, priceCents }: { id: string; name: string; priceCents: number }) {
                  const { dispatch } = useCart()
                  return <button onClick={() => dispatch({ type: 'added', item: { id, name, priceCents } })}>Add to cart</button>
                }
                ''',
                "tsx",
            ),
        ],
        [
            "A reducer is a pure function `(state, action) => newState`; dispatch actions that describe what happened.",
            "Type actions as a discriminated union so that every case is checked.",
            "Context delivers values deep into the tree; wrap it in a hook that checks for the provider.",
            "Context consumers re-render on every value change; reach for a store with selectors when that hurts.",
        ],
        r'''
        // cart.tsx
        import { createContext, useContext, useReducer, type Dispatch, type ReactNode } from 'react'

        export interface CartLine { id: string; name: string; priceCents: number; qty: number }
        export type CartAction =
          | { type: 'added'; item: Omit<CartLine, 'qty'> }
          | { type: 'quantityChanged'; id: string; qty: number }
          | { type: 'cleared' }

        export function cartReducer(lines: CartLine[], action: CartAction): CartLine[] {
          switch (action.type) {
            case 'added':
              return lines.some((l) => l.id === action.item.id)
                ? lines.map((l) => (l.id === action.item.id ? { ...l, qty: l.qty + 1 } : l))
                : [...lines, { ...action.item, qty: 1 }]
            case 'quantityChanged':
              return action.qty <= 0
                ? lines.filter((l) => l.id !== action.id)
                : lines.map((l) => (l.id === action.id ? { ...l, qty: action.qty } : l))
            case 'cleared':
              return []
          }
        }

        const CartContext = createContext<{ lines: CartLine[]; dispatch: Dispatch<CartAction> } | null>(null)

        export function CartProvider({ children }: { children: ReactNode }) {
          const [lines, dispatch] = useReducer(cartReducer, [])
          return <CartContext value={{ lines, dispatch }}>{children}</CartContext>
        }

        export function useCart() {
          const context = useContext(CartContext)
          if (!context) throw new Error('useCart must be used inside <CartProvider>')
          const count = context.lines.reduce((n, l) => n + l.qty, 0)
          const totalCents = context.lines.reduce((sum, l) => sum + l.qty * l.priceCents, 0)
          return { ...context, count, totalCents }
        }

        export function CartBadge() {
          const { count, totalCents } = useCart()
          return <p aria-label="cart summary">{count} items, ${(totalCents / 100).toFixed(2)}</p>
        }

        export function AddButton({ id, name, priceCents }: Omit<CartLine, 'qty'>) {
          const { dispatch } = useCart()
          return <button onClick={() => dispatch({ type: 'added', item: { id, name, priceCents } })}>Add {name}</button>
        }

        // cart.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { expect, it } from 'vitest'
        import { AddButton, CartBadge, CartProvider, cartReducer } from './cart'

        it('reduces cart actions', () => {
          const item = { id: 'kb', name: 'Keyboard', priceCents: 8999 }
          let lines = cartReducer([], { type: 'added', item })
          lines = cartReducer(lines, { type: 'added', item })
          expect(lines).toEqual([{ ...item, qty: 2 }])
          expect(cartReducer(lines, { type: 'quantityChanged', id: 'kb', qty: 0 })).toEqual([])
        })

        it('shares the cart between distant components', async () => {
          const user = userEvent.setup()
          render(
            <CartProvider>
              <CartBadge />
              <AddButton id="kb" name="Keyboard" priceCents={8999} />
              <AddButton id="ms" name="Mouse" priceCents={2500} />
            </CartProvider>,
          )
          await user.click(screen.getByText('Add Keyboard'))
          await user.click(screen.getByText('Add Mouse'))
          await user.click(screen.getByText('Add Keyboard'))
          expect(screen.getByLabelText('cart summary')).toHaveTextContent('3 items, $204.98')
        })
        ''',
        [
            question("What must a reducer avoid?",
                     ["Returning a new object", "Side effects such as fetching or mutating its inputs", "Switch statements", "TypeScript types"], 1,
                     "Reducers must be pure so that React can call them predictably, even more than once."),
            question("What problem does Context solve?",
                     ["Making components faster", "Passing values deep into the tree without threading props through every level", "Fetching data", "Styling components"], 1,
                     "It avoids 'prop drilling'. It isn't a performance tool: consumers re-render when the value changes."),
            question("A component calls `useCart()` but isn't inside `<CartProvider>`. What should happen?",
                     ["It silently gets undefined", "The hook throws a clear error explaining the missing provider", "React creates a provider automatically", "The app reloads"], 1,
                     "Failing fast with a clear message beats debugging an undefined value later."),
        ],
        "tsx",
    ),
    # ------------------------------------------------------------------ Build the store
    "react-router": lesson(
        "Single-page apps change the URL without reloading the page. React Router maps URLs to components, reads path and query parameters, and navigates with links or code, so every page of the store has an address that can be bookmarked and shared.",
        [
            section(
                "Routes and layouts",
                "Wrap the app in `BrowserRouter` and declare `Routes`. A *layout route* renders shared UI (header, navigation, footer) and an `<Outlet />` where the matched child page appears. An `index` route matches the parent's exact path, and `*` catches unknown URLs for a 404 page. `NavLink` adds an `active` class to the link for the current page.",
                r'''
                import { BrowserRouter, Link, NavLink, Outlet, Route, Routes } from 'react-router'

                function Layout() {
                  return (
                    <>
                      <header>
                        <Link to="/">Store</Link>
                        <nav>
                          <NavLink to="/products">Products</NavLink>
                          <NavLink to="/cart">Cart</NavLink>
                        </nav>
                      </header>
                      <main><Outlet /></main>
                    </>
                  )
                }

                const Home = () => <h1>Welcome</h1>
                const Products = () => <h1>Products</h1>
                const Cart = () => <h1>Your cart</h1>
                const NotFound = () => <h1>Page not found</h1>

                export default function App() {
                  return (
                    <BrowserRouter>
                      <Routes>
                        <Route element={<Layout />}>
                          <Route index element={<Home />} />
                          <Route path="products" element={<Products />} />
                          <Route path="cart" element={<Cart />} />
                          <Route path="*" element={<NotFound />} />
                        </Route>
                      </Routes>
                    </BrowserRouter>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Path parameters and search parameters",
                "A route such as `products/:id` captures part of the path, which you read with `useParams`. Query strings such as `?q=lamp&sort=price` are perfect for filters: read and write them with `useSearchParams`, so the filters survive a reload and can be shared as a link.",
                r'''
                import { Link, useParams, useSearchParams } from 'react-router'

                const PRODUCTS = [
                  { id: 'kb-1', name: 'Mechanical keyboard' },
                  { id: 'ms-2', name: 'Wireless mouse' },
                ]

                export function ProductList() {
                  const [params, setParams] = useSearchParams()
                  const q = params.get('q') ?? ''
                  const visible = PRODUCTS.filter((p) => p.name.toLowerCase().includes(q.toLowerCase()))
                  return (
                    <>
                      <input aria-label="Search" value={q} onChange={(e) => setParams(e.target.value ? { q: e.target.value } : {})} />
                      <ul>{visible.map((p) => <li key={p.id}><Link to={`/products/${p.id}`}>{p.name}</Link></li>)}</ul>
                    </>
                  )
                }

                export function ProductPage() {
                  const { id } = useParams()
                  const product = PRODUCTS.find((p) => p.id === id)
                  if (!product) return <h1>Product not found</h1>
                  return <h1>{product.name}</h1>
                }
                ''',
                "tsx",
            ),
            section(
                "Navigate in code and protect routes",
                "`useNavigate()` returns a function for redirects after an action, such as going to the order page after checkout. A guard component checks whether the user is signed in and renders `<Navigate to=\"/login\" replace />` if not, remembering where they were going. Route guards only shape the UI: the server must still check permissions on every request.",
                r'''
                import type { ReactNode } from 'react'
                import { Navigate, useLocation, useNavigate } from 'react-router'

                export function RequireAuth({ user, children }: { user: { email: string } | null; children: ReactNode }) {
                  const location = useLocation()
                  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />
                  return children
                }

                export function LoginSuccess() {
                  const navigate = useNavigate()
                  const location = useLocation()
                  const from = (location.state as { from?: string } | null)?.from ?? '/account'
                  return <button onClick={() => navigate(from, { replace: true })}>Continue</button>
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Declare routes with `Routes` and `Route`; layout routes render shared UI around an `Outlet`.",
            "Read path parameters with `useParams` and keep filters in the URL with `useSearchParams`.",
            "Navigate with `Link`/`NavLink`, or with `useNavigate()` after an action.",
            "Guard private pages with a component that renders `<Navigate>`, and still enforce access on the server.",
        ],
        r'''
        // AppRoutes.tsx
        import type { ReactNode } from 'react'
        import { Link, Navigate, Route, Routes, useLocation, useParams, useSearchParams } from 'react-router'

        const PRODUCTS = [
          { id: 'kb-1', name: 'Mechanical keyboard' },
          { id: 'ms-2', name: 'Wireless mouse' },
        ]

        function ProductList() {
          const [params] = useSearchParams()
          const q = (params.get('q') ?? '').toLowerCase()
          return (
            <ul>
              {PRODUCTS.filter((p) => p.name.toLowerCase().includes(q)).map((p) => (
                <li key={p.id}><Link to={`/products/${p.id}`}>{p.name}</Link></li>
              ))}
            </ul>
          )
        }

        function ProductPage() {
          const { id } = useParams()
          const product = PRODUCTS.find((p) => p.id === id)
          return <h1>{product ? product.name : 'Product not found'}</h1>
        }

        function RequireAuth({ user, children }: { user: string | null; children: ReactNode }) {
          const location = useLocation()
          return user ? children : <Navigate to="/login" replace state={{ from: location.pathname }} />
        }

        export function AppRoutes({ user }: { user: string | null }) {
          return (
            <Routes>
              <Route path="/" element={<h1>Welcome</h1>} />
              <Route path="/products" element={<ProductList />} />
              <Route path="/products/:id" element={<ProductPage />} />
              <Route path="/login" element={<h1>Sign in</h1>} />
              <Route path="/account" element={<RequireAuth user={user}><h1>Your account</h1></RequireAuth>} />
              <Route path="*" element={<h1>Page not found</h1>} />
            </Routes>
          )
        }

        // AppRoutes.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { MemoryRouter } from 'react-router'
        import { expect, it } from 'vitest'
        import { AppRoutes } from './AppRoutes'

        const renderAt = (url: string, user: string | null = null) =>
          render(<MemoryRouter initialEntries={[url]}><AppRoutes user={user} /></MemoryRouter>)

        it('filters by the q search parameter and opens a product', async () => {
          renderAt('/products?q=mouse')
          expect(screen.getAllByRole('link')).toHaveLength(1)
          await userEvent.setup().click(screen.getByRole('link', { name: 'Wireless mouse' }))
          expect(screen.getByRole('heading')).toHaveTextContent('Wireless mouse')
        })

        it('redirects guests away from the account page', () => {
          renderAt('/account')
          expect(screen.getByRole('heading')).toHaveTextContent('Sign in')
        })

        it('shows the account page to signed-in users', () => {
          renderAt('/account', 'ada@example.com')
          expect(screen.getByRole('heading')).toHaveTextContent('Your account')
        })

        it('shows a 404 page for unknown paths', () => {
          renderAt('/nope')
          expect(screen.getByRole('heading')).toHaveTextContent('Page not found')
        })
        ''',
        [
            question("Which hook reads `kb-1` from the URL `/products/kb-1` with the route `products/:id`?",
                     ["`useSearchParams`", "`useParams`", "`useLocation().hash`", "`useNavigate`"], 1,
                     "`useParams` returns the named path segments, here `{ id: 'kb-1' }`."),
            question("Why keep product filters in the URL's search parameters?",
                     ["It's faster than state", "Filters survive reloads and the view can be bookmarked or shared", "React requires it", "It hides them from users"], 1,
                     "The URL becomes the source of truth for what the page shows."),
            question("Does a `RequireAuth` route guard make a page secure?",
                     ["Yes, completely", "No: it only hides UI; the API must still check permissions on every request", "Only in production builds", "Only with HTTPS"], 1,
                     "Anyone can call the API directly or change the client code, so authorisation belongs on the server."),
        ],
        "tsx",
    ),
    "react-server-state": lesson(
        "Data from a server is different from UI state: it's shared, it can go stale, and it needs caching, retries and refetching. TanStack Query handles all of that. You describe each query with a key and a fetch function, and it caches the results, removes duplicate requests and keeps the UI in sync.",
        [
            section(
                "Set up and query",
                "Create one `QueryClient` and provide it at the top of the app. `useQuery` takes a `queryKey`, which identifies the data in the cache (include every variable the fetch depends on), and a `queryFn` that returns a promise or throws. It gives you `data`, `isPending`, `isError`, `error` and `isFetching` (a background refresh). `staleTime` sets how long data counts as fresh before being refetched.",
                r'''
                import { QueryClient, QueryClientProvider, useQuery } from '@tanstack/react-query'
                import type { ReactNode } from 'react'

                const queryClient = new QueryClient({ defaultOptions: { queries: { staleTime: 30_000 } } })

                export function Providers({ children }: { children: ReactNode }) {
                  return <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
                }

                interface Product { id: string; name: string; priceCents: number }

                async function fetchProducts(category: string): Promise<Product[]> {
                  const response = await fetch(`/api/products?category=${encodeURIComponent(category)}`)
                  if (!response.ok) throw new Error(`Failed to load products (${response.status})`)
                  return response.json()
                }

                export function ProductList({ category }: { category: string }) {
                  const { data, isPending, isError, error, isFetching } = useQuery({
                    queryKey: ['products', category],        // cached separately for each category
                    queryFn: () => fetchProducts(category),
                  })
                  if (isPending) return <p>Loading…</p>
                  if (isError) return <p role="alert">{error.message}</p>
                  return (
                    <>
                      {isFetching && <small>Refreshing…</small>}
                      <ul>{data.map((p) => <li key={p.id}>{p.name}</li>)}</ul>
                    </>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Mutations and cache invalidation",
                "Changes to server data go through `useMutation`, which tracks pending and error states. When a mutation succeeds, invalidate the queries it affected, and TanStack Query refetches them, so every component showing that data updates.",
                r'''
                import { useMutation, useQueryClient } from '@tanstack/react-query'

                interface ReviewInput { productId: string; rating: number; text: string }

                async function postReview(input: ReviewInput) {
                  const response = await fetch(`/api/products/${input.productId}/reviews`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(input),
                  })
                  if (!response.ok) throw new Error('Could not save your review')
                  return response.json()
                }

                export function QuickReview({ productId }: { productId: string }) {
                  const queryClient = useQueryClient()
                  const mutation = useMutation({
                    mutationFn: postReview,
                    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['product', productId] }),   // refetch
                  })
                  return (
                    <>
                      <button disabled={mutation.isPending} onClick={() => mutation.mutate({ productId, rating: 5, text: 'Great!' })}>
                        {mutation.isPending ? 'Saving…' : 'Leave a 5-star review'}
                      </button>
                      {mutation.isError && <p role="alert">{mutation.error.message}</p>}
                    </>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Optimistic updates",
                "For actions that almost always succeed, such as adding to a wishlist, update the cached data immediately and roll back if the request fails. Cancel in-flight queries first so that they don't overwrite your optimistic change, and refetch when the mutation settles to end up with the server's truth.",
                r'''
                import { useMutation, useQueryClient } from '@tanstack/react-query'

                type Wishlist = string[]

                export function useToggleWishlist() {
                  const queryClient = useQueryClient()
                  return useMutation({
                    mutationFn: async (productId: string) => {
                      const response = await fetch(`/api/wishlist/${productId}`, { method: 'POST' })
                      if (!response.ok) throw new Error('Wishlist update failed')
                    },
                    onMutate: async (productId) => {
                      await queryClient.cancelQueries({ queryKey: ['wishlist'] })
                      const previous = queryClient.getQueryData<Wishlist>(['wishlist']) ?? []
                      queryClient.setQueryData<Wishlist>(['wishlist'], previous.includes(productId)
                        ? previous.filter((id) => id !== productId)
                        : [...previous, productId])
                      return { previous }                          // passed to onError for the rollback
                    },
                    onError: (_error, _productId, context) => {
                      if (context) queryClient.setQueryData(['wishlist'], context.previous)   // undo
                    },
                    onSettled: () => queryClient.invalidateQueries({ queryKey: ['wishlist'] }),
                  })
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Server data needs caching, deduplication, refetching and retries: let TanStack Query handle them.",
            "Put every variable the fetch depends on into the `queryKey`.",
            "Throw from `queryFn` on HTTP errors so `isError` and `error` work.",
            "After a successful mutation, invalidate the affected queries.",
            "Optimistic updates change the cache immediately and roll back on error.",
        ],
        r'''
        // ProductList.tsx
        import { useQuery } from '@tanstack/react-query'

        interface Product { id: string; name: string }

        async function fetchProducts(category: string): Promise<Product[]> {
          const response = await fetch(`/api/products?category=${encodeURIComponent(category)}`)
          if (!response.ok) throw new Error(`Failed to load products (${response.status})`)
          return response.json()
        }

        export function ProductList({ category }: { category: string }) {
          const { data, isPending, isError, error } = useQuery({
            queryKey: ['products', category],
            queryFn: () => fetchProducts(category),
          })
          if (isPending) return <p>Loading…</p>
          if (isError) return <p role="alert">{error.message}</p>
          return <ul>{data.map((p) => <li key={p.id}>{p.name}</li>)}</ul>
        }

        // ProductList.test.tsx
        import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
        import { render, screen } from '@testing-library/react'
        import { afterEach, expect, it, vi } from 'vitest'
        import { ProductList } from './ProductList'

        afterEach(() => vi.unstubAllGlobals())

        function renderWithClient(ui: React.ReactElement) {
          const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })   // fail fast in tests
          return render(<QueryClientProvider client={client}>{ui}</QueryClientProvider>)
        }

        it('loads products once and serves the second component from the cache', async () => {
          const fetchMock = vi.fn(async () => new Response(JSON.stringify([{ id: '1', name: 'Keyboard' }])))
          vi.stubGlobal('fetch', fetchMock)
          renderWithClient(<><ProductList category="tech" /><ProductList category="tech" /></>)
          expect(await screen.findAllByText('Keyboard')).toHaveLength(2)
          expect(fetchMock).toHaveBeenCalledTimes(1)                     // deduplicated by the query key
        })

        it('shows the error message', async () => {
          vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 503 })))
          renderWithClient(<ProductList category="tech" />)
          expect(await screen.findByRole('alert')).toHaveTextContent('Failed to load products (503)')
        })
        ''',
        [
            question("Two components on the page call `useQuery` with the same `queryKey`. How many requests are made?",
                     ["Two", "One: the requests are deduplicated and the result is shared from the cache", "None", "It depends on the component order"], 1,
                     "The query key identifies the data; identical keys share one request and one cache entry."),
            question("Why must `queryFn` throw when `response.ok` is false?",
                     ["fetch already throws on 404 and 500", "`fetch` only rejects on network errors, so without throwing an HTTP error looks like success", "To trigger a page reload", "It doesn't need to"], 1,
                     "Throwing lets TanStack Query set `isError`, keep `error` and apply its retry logic."),
            question("After posting a new review, how do you make the product page show it?",
                     ["Reload the page", "Invalidate the product's query in `onSuccess` so it refetches", "Clear localStorage", "Change the component key"], 1,
                     "Invalidation marks the cached data stale and refetches it for every component using it."),
        ],
        "tsx",
    ),
    "react-redux-store": lesson(
        "For state that many distant components read and change, such as a shopping cart, a dedicated store keeps the logic in one place and lets each component subscribe to just the part it needs. Redux Toolkit is the standard, structured option; Zustand is a minimal alternative.",
        [
            section(
                "A slice and a store",
                "`createSlice` defines a piece of state, its reducers and the matching action creators in one place. Inside its reducers you can write code that looks like mutation; Immer turns it into an immutable update. `configureStore` combines the slices and sets up DevTools, and you derive the `RootState` and `AppDispatch` types from the store itself.",
                r'''
                // store.ts
                import { configureStore, createSlice, type PayloadAction } from '@reduxjs/toolkit'

                export interface CartLine { id: string; name: string; priceCents: number; qty: number }

                const cartSlice = createSlice({
                  name: 'cart',
                  initialState: { lines: [] as CartLine[] },
                  reducers: {
                    added(state, action: PayloadAction<Omit<CartLine, 'qty'>>) {
                      const line = state.lines.find((l) => l.id === action.payload.id)
                      if (line) line.qty += 1                       // Immer turns this into an immutable update
                      else state.lines.push({ ...action.payload, qty: 1 })
                    },
                    quantityChanged(state, action: PayloadAction<{ id: string; qty: number }>) {
                      const { id, qty } = action.payload
                      state.lines = qty <= 0
                        ? state.lines.filter((l) => l.id !== id)
                        : state.lines.map((l) => (l.id === id ? { ...l, qty } : l))
                    },
                    cleared(state) {
                      state.lines = []
                    },
                  },
                })

                export const { added, quantityChanged, cleared } = cartSlice.actions

                export const store = configureStore({ reducer: { cart: cartSlice.reducer } })
                export type RootState = ReturnType<typeof store.getState>
                export type AppDispatch = typeof store.dispatch
                ''',
                "tsx",
            ),
            section(
                "Selectors and typed hooks",
                "Create typed versions of `useSelector` and `useDispatch` once, with `.withTypes`. A component re-renders only when the value its selector returns changes. `createSelector` memoises derived values such as the item count and the total, so they're recalculated only when the cart lines change. Wrap the app in `<Provider store={store}>`.",
                r'''
                // hooks.ts
                import { createSelector } from '@reduxjs/toolkit'
                import { useDispatch, useSelector } from 'react-redux'
                import type { AppDispatch, RootState } from './store'

                export const useAppDispatch = useDispatch.withTypes<AppDispatch>()
                export const useAppSelector = useSelector.withTypes<RootState>()

                const selectLines = (state: RootState) => state.cart.lines
                export const selectCount = createSelector([selectLines], (lines) => lines.reduce((n, l) => n + l.qty, 0))
                export const selectTotalCents = createSelector([selectLines], (lines) =>
                  lines.reduce((sum, l) => sum + l.qty * l.priceCents, 0))

                // CartSummary.tsx
                import { Provider } from 'react-redux'
                import { added, store } from './store'
                import { selectCount, selectTotalCents, useAppDispatch, useAppSelector } from './hooks'

                function CartSummary() {
                  const count = useAppSelector(selectCount)          // re-renders only when the count changes
                  const total = useAppSelector(selectTotalCents)
                  return <p>{count} items, ${(total / 100).toFixed(2)}</p>
                }

                function AddButton() {
                  const dispatch = useAppDispatch()
                  return <button onClick={() => dispatch(added({ id: 'kb', name: 'Keyboard', priceCents: 8999 }))}>Add keyboard</button>
                }

                export function App() {
                  return (
                    <Provider store={store}>
                      <AddButton />
                      <CartSummary />
                    </Provider>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "The same cart in Zustand, and how to choose",
                "Zustand creates a store as a hook in a few lines, with no provider, actions or reducers, and its `persist` middleware saves state to localStorage. Components pass a selector to read only what they need.\n\n"
                "- **Context + useReducer**: small apps, or state that rarely changes (theme, signed-in user).\n"
                "- **Zustand**: small to medium apps that want a simple global store.\n"
                "- **Redux Toolkit**: large apps and teams that value structure, DevTools time-travel debugging and RTK Query.\n"
                "- **TanStack Query** (or RTK Query): data that comes from the server. Don't copy server data into a client store.",
                r'''
                // cartStore.ts
                import { create } from 'zustand'
                import { persist } from 'zustand/middleware'

                interface Line { id: string; name: string; priceCents: number; qty: number }
                interface CartStore {
                  lines: Line[]
                  add: (item: Omit<Line, 'qty'>) => void
                  remove: (id: string) => void
                }

                export const useCartStore = create<CartStore>()(
                  persist(
                    (set) => ({
                      lines: [],
                      add: (item) => set((state) => ({
                        lines: state.lines.some((l) => l.id === item.id)
                          ? state.lines.map((l) => (l.id === item.id ? { ...l, qty: l.qty + 1 } : l))
                          : [...state.lines, { ...item, qty: 1 }],
                      })),
                      remove: (id) => set((state) => ({ lines: state.lines.filter((l) => l.id !== id) })),
                    }),
                    { name: 'cart' },                                // saved in localStorage under "cart"
                  ),
                )

                // In any component, with no provider needed:
                //   const count = useCartStore((s) => s.lines.reduce((n, l) => n + l.qty, 0))
                //   const add = useCartStore((s) => s.add)
                ''',
                "tsx",
            ),
        ],
        [
            "`createSlice` bundles state, reducers and action creators; Immer allows 'mutating' code safely.",
            "Derive `RootState` and `AppDispatch` from the store, and create typed hooks with `.withTypes`.",
            "Components re-render only when their selector's result changes; memoise derived data with `createSelector`.",
            "Zustand gives a global store in a few lines; Context suits small, rarely changing state.",
            "Keep server data in TanStack Query or RTK Query, not copied into a client store.",
        ],
        r'''
        // cartStore.ts
        import { configureStore, createSelector, createSlice, type PayloadAction } from '@reduxjs/toolkit'

        export interface CartLine { id: string; name: string; priceCents: number; qty: number }
        export interface CartState { lines: CartLine[] }

        const cartSlice = createSlice({
          name: 'cart',
          initialState: { lines: [] } as CartState,
          reducers: {
            added(state, action: PayloadAction<Omit<CartLine, 'qty'>>) {
              const line = state.lines.find((l) => l.id === action.payload.id)
              if (line) line.qty += 1
              else state.lines.push({ ...action.payload, qty: 1 })
            },
            quantityChanged(state, action: PayloadAction<{ id: string; qty: number }>) {
              const { id, qty } = action.payload
              state.lines = qty <= 0 ? state.lines.filter((l) => l.id !== id) : state.lines.map((l) => (l.id === id ? { ...l, qty } : l))
            },
            cleared: () => ({ lines: [] }),
          },
        })

        export const { added, quantityChanged, cleared } = cartSlice.actions

        export function loadSavedCart(): CartState | undefined {
          const saved = localStorage.getItem('cart')
          return saved ? (JSON.parse(saved) as CartState) : undefined
        }

        export function makeStore(saved: CartState | undefined = loadSavedCart()) {
          const store = configureStore({
            reducer: { cart: cartSlice.reducer },
            preloadedState: saved ? { cart: saved } : undefined,
          })
          store.subscribe(() => localStorage.setItem('cart', JSON.stringify(store.getState().cart)))   // persist
          return store
        }

        export type AppStore = ReturnType<typeof makeStore>
        export type RootState = ReturnType<AppStore['getState']>

        const selectLines = (state: RootState) => state.cart.lines
        export const selectCount = createSelector([selectLines], (lines) => lines.reduce((n, l) => n + l.qty, 0))
        export const selectTotalCents = createSelector([selectLines], (lines) => lines.reduce((s, l) => s + l.qty * l.priceCents, 0))

        // CartPage.tsx
        import { Provider, useDispatch, useSelector } from 'react-redux'
        import { added, quantityChanged, selectCount, selectTotalCents, type AppStore, type RootState } from './cartStore'

        const useAppSelector = useSelector.withTypes<RootState>()
        const useAppDispatch = useDispatch.withTypes<AppStore['dispatch']>()

        function CartPage() {
          const lines = useAppSelector((s) => s.cart.lines)
          const count = useAppSelector(selectCount)
          const total = useAppSelector(selectTotalCents)
          const dispatch = useAppDispatch()
          return (
            <section>
              <button onClick={() => dispatch(added({ id: 'kb', name: 'Keyboard', priceCents: 8999 }))}>Add keyboard</button>
              <ul>
                {lines.map((l) => (
                  <li key={l.id}>
                    {l.name} × {l.qty}
                    <button aria-label={`Remove ${l.name}`} onClick={() => dispatch(quantityChanged({ id: l.id, qty: 0 }))}>×</button>
                  </li>
                ))}
              </ul>
              <p aria-label="summary">{count} items, ${(total / 100).toFixed(2)}</p>
            </section>
          )
        }

        export function CartApp({ store }: { store: AppStore }) {
          return <Provider store={store}><CartPage /></Provider>
        }

        // cartStore.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { beforeEach, expect, it } from 'vitest'
        import { CartApp } from './CartPage'
        import { added, makeStore, selectCount, selectTotalCents } from './cartStore'

        beforeEach(() => localStorage.clear())

        it('adds items and computes totals', () => {
          const store = makeStore()
          store.dispatch(added({ id: 'kb', name: 'Keyboard', priceCents: 8999 }))
          store.dispatch(added({ id: 'kb', name: 'Keyboard', priceCents: 8999 }))
          expect(selectCount(store.getState())).toBe(2)
          expect(selectTotalCents(store.getState())).toBe(17998)
        })

        it('persists the cart and restores it in a new store', () => {
          makeStore().dispatch(added({ id: 'ms', name: 'Mouse', priceCents: 2500 }))
          expect(selectCount(makeStore().getState())).toBe(1)          // loaded from localStorage
        })

        it('updates the UI through the store', async () => {
          const user = userEvent.setup()
          render(<CartApp store={makeStore()} />)
          await user.click(screen.getByText('Add keyboard'))
          await user.click(screen.getByText('Add keyboard'))
          expect(screen.getByLabelText('summary')).toHaveTextContent('2 items, $179.98')
          await user.click(screen.getByLabelText('Remove Keyboard'))
          expect(screen.getByLabelText('summary')).toHaveTextContent('0 items, $0.00')
        })
        ''',
        [
            question("Inside a Redux Toolkit reducer you write `state.lines.push(line)`. Why is that allowed?",
                     ["Redux allows mutation now", "Immer records the change on a draft and produces a new immutable state", "It isn't allowed", "Because lines is an array"], 1,
                     "createSlice wraps reducers in Immer, so 'mutating' a draft yields a safe, immutable update."),
            question("When does a component using `useSelector(selectCount)` re-render?",
                     ["On every store update", "When the value returned by its selector changes", "Never", "Only when its parent renders"], 1,
                     "react-redux compares the selected value after each update and re-renders only when it differs."),
            question("Where should the list of products fetched from the API live?",
                     ["Copied into the Redux cart slice", "In a server-state cache such as TanStack Query or RTK Query", "In localStorage", "In a global variable"], 1,
                     "Server data needs caching and refetching; client stores are for client state such as the cart."),
        ],
        "tsx",
    ),
    "react-forms": lesson(
        "Forms are where users meet your validation rules. React Hook Form keeps inputs fast by not re-rendering on every keystroke, and Zod defines the rules once as a schema that also produces the TypeScript type. Show clear, accessible errors, and never rely on client-side validation alone.",
        [
            section(
                "Define the schema",
                "A Zod schema describes the valid shape of the form's values and the error message for each rule. `z.infer` turns it into a TypeScript type, so the validation rules and the types can never drift apart. The same schema can validate data anywhere: in the form, in a fetch wrapper, or in a Node backend.",
                r'''
                // schema.ts
                import { z } from 'zod'

                export const checkoutSchema = z.object({
                  name: z.string().trim().min(2, 'Enter your full name'),
                  email: z.email('Enter a valid email address'),
                  address: z.string().trim().min(5, 'Enter your street address'),
                  postcode: z.string().trim().regex(/^[A-Za-z0-9 -]{3,10}$/, 'Enter a valid postcode'),
                  quantity: z.number('Enter a number').int().min(1, 'At least 1').max(10, 'At most 10 per order'),
                })

                export type CheckoutValues = z.infer<typeof checkoutSchema>
                ''',
                "tsx",
            ),
            section(
                "Connect it with React Hook Form",
                "`useForm` with `zodResolver(schema)` validates on submit and returns typed, parsed values. `register('field')` connects an input (add `valueAsNumber` for numbers), `handleSubmit` runs validation before your submit function, and `formState` holds `errors` and `isSubmitting`. Link each error to its input with `aria-invalid` and `aria-describedby` so that screen readers announce it.",
                r'''
                // CheckoutForm.tsx
                import { useForm } from 'react-hook-form'
                import { zodResolver } from '@hookform/resolvers/zod'
                import { checkoutSchema, type CheckoutValues } from './schema'

                export function CheckoutForm({ onSubmit }: { onSubmit: (values: CheckoutValues) => Promise<void> }) {
                  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<CheckoutValues>({
                    resolver: zodResolver(checkoutSchema),
                    defaultValues: { quantity: 1 },
                  })

                  return (
                    <form onSubmit={handleSubmit(onSubmit)} noValidate>
                      <label htmlFor="email">Email</label>
                      <input id="email" type="email" autoComplete="email" {...register('email')}
                             aria-invalid={!!errors.email} aria-describedby="email-error" />
                      {errors.email && <p id="email-error" role="alert">{errors.email.message}</p>}

                      <label htmlFor="quantity">Quantity</label>
                      <input id="quantity" type="number" {...register('quantity', { valueAsNumber: true })} />
                      {errors.quantity && <p role="alert">{errors.quantity.message}</p>}

                      <button type="submit" disabled={isSubmitting}>{isSubmitting ? 'Placing order…' : 'Place order'}</button>
                    </form>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Server errors, and validating on the server",
                "Client-side validation is for a good experience; the server must validate again, because anyone can call your API directly. When the server rejects a field (FastAPI returns 422 with the location of each error), map those errors back onto the fields with `setError`, and show a form-level message for everything else.",
                r'''
                // submitOrder.ts
                import type { UseFormSetError } from 'react-hook-form'
                import type { CheckoutValues } from './schema'

                interface FastApiError { detail: { loc: (string | number)[]; msg: string }[] | string }

                export async function submitOrder(values: CheckoutValues, setError: UseFormSetError<CheckoutValues>) {
                  const response = await fetch('/api/orders', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(values),
                  })
                  if (response.status === 422) {
                    const body = (await response.json()) as FastApiError
                    if (Array.isArray(body.detail)) {
                      for (const issue of body.detail) {
                        const field = issue.loc.at(-1) as keyof CheckoutValues     // e.g. ["body", "email"]
                        setError(field, { type: 'server', message: issue.msg })
                      }
                    }
                    return
                  }
                  if (!response.ok) setError('root.server', { type: 'server', message: 'Something went wrong. Please try again.' })
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Define validation once with Zod and derive the TypeScript type with `z.infer`.",
            "React Hook Form avoids a re-render per keystroke; connect inputs with `register`.",
            "Use `valueAsNumber` for number inputs, and disable the submit button while submitting.",
            "Link errors to inputs with `aria-invalid` and `aria-describedby`, and announce them with `role=\"alert\"`.",
            "Always validate again on the server, and map server errors back with `setError`.",
        ],
        r'''
        // CheckoutForm.tsx
        import { zodResolver } from '@hookform/resolvers/zod'
        import { useForm } from 'react-hook-form'
        import { z } from 'zod'

        export const checkoutSchema = z.object({
          name: z.string().trim().min(2, 'Enter your full name'),
          email: z.email('Enter a valid email address'),
          postcode: z.string().trim().regex(/^[A-Za-z0-9 -]{3,10}$/, 'Enter a valid postcode'),
          quantity: z.number('Enter a number').int().min(1, 'At least 1').max(10, 'At most 10 per order'),
        })
        export type CheckoutValues = z.infer<typeof checkoutSchema>

        const FIELDS = [
          { name: 'name', label: 'Full name', type: 'text' },
          { name: 'email', label: 'Email', type: 'email' },
          { name: 'postcode', label: 'Postcode', type: 'text' },
        ] as const

        export function CheckoutForm({ onSubmit }: { onSubmit: (values: CheckoutValues) => Promise<void> }) {
          const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<CheckoutValues>({
            resolver: zodResolver(checkoutSchema),
            defaultValues: { quantity: 1 },
          })
          return (
            <form onSubmit={handleSubmit(onSubmit)} noValidate>
              {FIELDS.map((field) => (
                <div key={field.name}>
                  <label htmlFor={field.name}>{field.label}</label>
                  <input id={field.name} type={field.type} {...register(field.name)}
                         aria-invalid={!!errors[field.name]} aria-describedby={`${field.name}-error`} />
                  {errors[field.name] && <p id={`${field.name}-error`} role="alert">{errors[field.name]?.message}</p>}
                </div>
              ))}
              <label htmlFor="quantity">Quantity</label>
              <input id="quantity" type="number" {...register('quantity', { valueAsNumber: true })} />
              {errors.quantity && <p role="alert">{errors.quantity.message}</p>}
              <button type="submit" disabled={isSubmitting}>Place order</button>
            </form>
          )
        }

        // CheckoutForm.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { expect, it, vi } from 'vitest'
        import { CheckoutForm, type CheckoutValues } from './CheckoutForm'

        it('shows field errors and does not submit invalid data', async () => {
          const user = userEvent.setup()
          const onSubmit = vi.fn(async () => {})
          render(<CheckoutForm onSubmit={onSubmit} />)
          await user.type(screen.getByLabelText('Email'), 'not-an-email')
          await user.click(screen.getByRole('button', { name: 'Place order' }))
          expect(await screen.findByText('Enter a valid email address')).toBeInTheDocument()
          expect(screen.getByText('Enter your full name')).toBeInTheDocument()
          expect(screen.getByLabelText('Email')).toHaveAttribute('aria-invalid', 'true')
          expect(onSubmit).not.toHaveBeenCalled()
        })

        it('submits typed, trimmed values', async () => {
          const user = userEvent.setup()
          const onSubmit = vi.fn(async (_values: CheckoutValues) => {})
          render(<CheckoutForm onSubmit={onSubmit} />)
          await user.type(screen.getByLabelText('Full name'), '  Ada Lovelace ')
          await user.type(screen.getByLabelText('Email'), 'ada@example.com')
          await user.type(screen.getByLabelText('Postcode'), 'N1 9GU')
          await user.clear(screen.getByLabelText('Quantity'))
          await user.type(screen.getByLabelText('Quantity'), '2')
          await user.click(screen.getByRole('button', { name: 'Place order' }))
          expect(onSubmit).toHaveBeenCalledTimes(1)
          expect(onSubmit.mock.calls[0][0]).toEqual({ name: 'Ada Lovelace', email: 'ada@example.com', postcode: 'N1 9GU', quantity: 2 })
        })
        ''',
        [
            question("Why derive the form's TypeScript type with `z.infer<typeof schema>`?",
                     ["It's faster at runtime", "The validation rules and the type come from one source, so they can't drift apart", "TypeScript can't type forms otherwise", "Zod requires it"], 1,
                     "Changing the schema updates the type automatically."),
            question("Your form validates the email in the browser. Does the API still need to validate it?",
                     ["No", "Yes: anyone can call the API directly, bypassing the form", "Only in production", "Only for logged-in users"], 1,
                     "Client-side validation improves the experience; server-side validation protects your data."),
            question("Which attributes help screen-reader users understand a field error?",
                     ["`placeholder` and `title`", "`aria-invalid` on the input and `aria-describedby` pointing at the error message", "`tabIndex`", "`autoFocus`"], 1,
                     "They mark the field as invalid and connect it to the message that explains why."),
        ],
        "tsx",
    ),
    # ------------------------------------------------------------------ Sign-in and payments
    "react-email-otp": lesson(
        "One-time passcodes (OTPs) sent by email let users sign in without a password, or prove they own an email address. The security lives on the server: random codes, stored only as hashes, with a short expiry, single use, limited attempts and rate limits. The React side is a simple two-step form.",
        [
            section(
                "Generate, store and send the code",
                "Generate a 6-digit code with a cryptographically secure random generator (`secrets`), never `random`. Store only a keyed hash of it (HMAC with a server-side secret, or 'pepper'), with an expiry time and an attempt counter, in a database table or in Redis with a TTL. Limit how often codes can be sent to one address. Send the email through your provider's SMTP server or API (Amazon SES, SendGrid, Postmark, Resend...), and configure SPF, DKIM and DMARC so that it doesn't land in spam.",
                r'''
                import hashlib
                import hmac
                import os
                import secrets
                import smtplib
                import time
                from email.message import EmailMessage

                PEPPER = os.environ.get("OTP_PEPPER", "dev-only-pepper-change-me").encode()
                CODE_TTL, RESEND_AFTER, MAX_ATTEMPTS = 600, 60, 5      # seconds, seconds, tries


                def hash_code(email: str, code: str) -> str:
                    return hmac.new(PEPPER, f"{email}:{code}".encode(), hashlib.sha256).hexdigest()


                def send_email(to: str, subject: str, body: str) -> None:
                    """Send through your provider's SMTP server; credentials come from the environment."""
                    message = EmailMessage()
                    message["From"], message["To"], message["Subject"] = os.environ["MAIL_FROM"], to, subject
                    message.set_content(body)
                    with smtplib.SMTP(os.environ["SMTP_HOST"], int(os.environ.get("SMTP_PORT", "587"))) as smtp:
                        smtp.starttls()
                        smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
                        smtp.send_message(message)


                otps: dict[str, dict] = {}             # use a database table, or Redis with a TTL, in production


                def request_code(email: str, now: float | None = None) -> bool:
                    now = time.time() if now is None else now
                    email = email.strip().lower()
                    current = otps.get(email)
                    if current and now - current["sent_at"] < RESEND_AFTER:
                        return False                                    # too soon: rate limited
                    code = f"{secrets.randbelow(10**6):06d}"            # 000000 to 999999, unpredictable
                    otps[email] = {"hash": hash_code(email, code), "expires_at": now + CODE_TTL,
                                   "attempts": 0, "sent_at": now}
                    send_email(email, "Your sign-in code",
                               f"Your code is {code}. It expires in 10 minutes. If you didn't ask for it, ignore this email.")
                    return True
                ''',
            ),
            section(
                "Verify the code safely",
                "Check that a code exists for the address, hasn't expired and hasn't used up its attempts; count the attempt *before* comparing, and compare hashes with `hmac.compare_digest` (constant time). Delete the code once it's used. Return the same response whether or not the address has an account, so the endpoint can't be used to discover users. On success, start a session in an `HttpOnly`, `Secure` cookie (or issue a JWT).",
                r'''
                from fastapi import FastAPI, HTTPException, Response
                from pydantic import BaseModel, EmailStr

                app = FastAPI()


                class CodeRequest(BaseModel):
                    email: EmailStr


                class CodeCheck(BaseModel):
                    email: EmailStr
                    code: str


                def verify_code(email: str, code: str, now: float | None = None) -> bool:
                    now = time.time() if now is None else now
                    email = email.strip().lower()
                    entry = otps.get(email)
                    if not entry or now > entry["expires_at"] or entry["attempts"] >= MAX_ATTEMPTS:
                        return False
                    entry["attempts"] += 1                              # count the attempt before comparing
                    if not hmac.compare_digest(entry["hash"], hash_code(email, code.strip())):
                        return False
                    del otps[email]                                     # single use
                    return True


                @app.post("/auth/otp/request", status_code=202)
                def otp_request(body: CodeRequest) -> dict:
                    request_code(body.email)
                    # The same answer whether or not the address has an account, or was rate limited.
                    return {"message": "If that address can sign in, a code is on its way."}


                @app.post("/auth/otp/verify")
                def otp_verify(body: CodeCheck, response: Response) -> dict:
                    if not verify_code(body.email, body.code):
                        raise HTTPException(400, "That code is invalid or has expired.")
                    session_token = secrets.token_urlsafe(32)           # store it server-side, mapped to the user
                    response.set_cookie("session", session_token, httponly=True, secure=True, samesite="lax",
                                        max_age=7 * 86400)
                    return {"email": body.email}
                ''',
            ),
            section(
                "The React screens",
                "The client is a two-step form: ask for the email, then for the code. Give the code field `inputMode=\"numeric\"` and `autoComplete=\"one-time-code\"`, so phones show a number pad and can fill the code in automatically. Show a resend countdown that matches the server's rate limit, keep error messages vague ('invalid or expired'), and send cookies with `credentials: 'include'`.",
                r'''
                import { useEffect, useState, type FormEvent } from 'react'

                function post(url: string, body: unknown): Promise<Response> {
                  return fetch(url, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(body),
                    credentials: 'include',                       // receive and send the session cookie
                  })
                }

                export function OtpLogin({ onSignedIn }: { onSignedIn: (email: string) => void }) {
                  const [step, setStep] = useState<'email' | 'code'>('email')
                  const [email, setEmail] = useState('')
                  const [code, setCode] = useState('')
                  const [error, setError] = useState('')
                  const [busy, setBusy] = useState(false)
                  const [resendIn, setResendIn] = useState(0)

                  useEffect(() => {
                    if (resendIn === 0) return
                    const id = setTimeout(() => setResendIn((s) => s - 1), 1000)
                    return () => clearTimeout(id)
                  }, [resendIn])

                  async function sendCode(event?: FormEvent) {
                    event?.preventDefault()
                    setBusy(true)
                    setError('')
                    const response = await post('/auth/otp/request', { email })
                    setBusy(false)
                    if (!response.ok) return setError('Please enter a valid email address.')
                    setStep('code')
                    setResendIn(60)
                  }

                  async function verify(event: FormEvent) {
                    event.preventDefault()
                    setBusy(true)
                    setError('')
                    const response = await post('/auth/otp/verify', { email, code })
                    setBusy(false)
                    if (!response.ok) return setError('That code is invalid or has expired.')
                    onSignedIn(email)
                  }

                  if (step === 'email') {
                    return (
                      <form onSubmit={sendCode}>
                        <label htmlFor="email">Email</label>
                        <input id="email" type="email" autoComplete="email" required value={email}
                               onChange={(e) => setEmail(e.target.value)} />
                        {error && <p role="alert">{error}</p>}
                        <button disabled={busy}>Email me a code</button>
                      </form>
                    )
                  }
                  return (
                    <form onSubmit={verify}>
                      <p>We sent a 6-digit code to {email}.</p>
                      <label htmlFor="code">Code</label>
                      <input id="code" inputMode="numeric" autoComplete="one-time-code" maxLength={6} required
                             value={code} onChange={(e) => setCode(e.target.value.replace(/\D/g, ''))} />
                      {error && <p role="alert">{error}</p>}
                      <button disabled={busy || code.length !== 6}>Sign in</button>
                      <button type="button" disabled={resendIn > 0 || busy} onClick={() => sendCode()}>
                        {resendIn > 0 ? `Resend in ${resendIn}s` : 'Resend code'}
                      </button>
                    </form>
                  )
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Generate codes with `secrets`, store only a keyed hash, and expire them within minutes.",
            "Codes are single-use, attempts are limited, and sending is rate-limited per address (and per IP).",
            "Compare with `hmac.compare_digest`, and respond identically whether or not an account exists.",
            "Start the session in an `HttpOnly`, `Secure`, `SameSite` cookie.",
            "Use `autoComplete=\"one-time-code\"` and `inputMode=\"numeric\"` on the code field.",
        ],
        r'''
        import hashlib
        import hmac
        import secrets

        from fastapi import FastAPI, HTTPException, Response
        from fastapi.testclient import TestClient
        from pydantic import BaseModel, EmailStr

        PEPPER = b"test-only-pepper-load-it-from-the-environment"
        CODE_TTL, RESEND_AFTER, MAX_ATTEMPTS = 600, 60, 5
        outbox: list[tuple[str, str]] = []             # stands in for the email provider
        otps: dict[str, dict] = {}
        sessions: dict[str, str] = {}
        clock = {"now": 1_000_000.0}                   # a clock the tests can move forward


        def now() -> float:
            return clock["now"]


        def hash_code(email: str, code: str) -> str:
            return hmac.new(PEPPER, f"{email}:{code}".encode(), hashlib.sha256).hexdigest()


        def send_email(to: str, body: str) -> None:
            outbox.append((to, body))


        class CodeRequest(BaseModel):
            email: EmailStr


        class CodeCheck(BaseModel):
            email: EmailStr
            code: str


        app = FastAPI()


        @app.post("/auth/otp/request", status_code=202)
        def otp_request(body: CodeRequest) -> dict:
            email = body.email.lower()
            current = otps.get(email)
            if not current or now() - current["sent_at"] >= RESEND_AFTER:
                code = f"{secrets.randbelow(10**6):06d}"
                otps[email] = {"hash": hash_code(email, code), "expires_at": now() + CODE_TTL,
                               "attempts": 0, "sent_at": now()}
                send_email(email, f"Your sign-in code is {code}. It expires in 10 minutes.")
            return {"message": "If that address can sign in, a code is on its way."}


        @app.post("/auth/otp/verify")
        def otp_verify(body: CodeCheck, response: Response) -> dict:
            email = body.email.lower()
            entry = otps.get(email)
            if not entry or now() > entry["expires_at"] or entry["attempts"] >= MAX_ATTEMPTS:
                raise HTTPException(400, "That code is invalid or has expired.")
            entry["attempts"] += 1
            if not hmac.compare_digest(entry["hash"], hash_code(email, body.code.strip())):
                raise HTTPException(400, "That code is invalid or has expired.")
            del otps[email]
            token = secrets.token_urlsafe(32)
            sessions[token] = email
            response.set_cookie("session", token, httponly=True, secure=True, samesite="lax", max_age=7 * 86400)
            return {"email": email}


        def last_code() -> str:
            return outbox[-1][1].split("code is ")[1][:6]


        def wrong(code: str) -> str:
            return "111111" if code != "111111" else "222222"


        client = TestClient(app)
        ada = {"email": "ada@example.com"}
        assert client.post("/auth/otp/request", json={"email": "not-an-email"}).status_code == 422
        assert client.post("/auth/otp/request", json={"email": "Ada@Example.com"}).status_code == 202
        code = last_code()
        assert otps["ada@example.com"]["hash"] != code                         # only a hash is stored

        client.post("/auth/otp/request", json=ada)                             # within 60 s: no second email
        assert len(outbox) == 1

        assert client.post("/auth/otp/verify", json={**ada, "code": wrong(code)}).status_code == 400
        signed_in = client.post("/auth/otp/verify", json={**ada, "code": code})
        assert signed_in.status_code == 200 and "httponly" in signed_in.headers["set-cookie"].lower()
        assert client.post("/auth/otp/verify", json={**ada, "code": code}).status_code == 400   # single use

        clock["now"] += 61
        client.post("/auth/otp/request", json=ada)
        for _ in range(MAX_ATTEMPTS):                                          # guessing locks the code
            client.post("/auth/otp/verify", json={**ada, "code": wrong(last_code())})
        assert client.post("/auth/otp/verify", json={**ada, "code": last_code()}).status_code == 400

        clock["now"] += 61
        client.post("/auth/otp/request", json=ada)
        clock["now"] += CODE_TTL + 1                                           # expired
        assert client.post("/auth/otp/verify", json={**ada, "code": last_code()}).status_code == 400
        print("all checks passed")
        ''',
        [
            question("Which is the right way to generate a 6-digit OTP in Python?",
                     ["`random.randint(100000, 999999)`", "`f\"{secrets.randbelow(10**6):06d}\"`", "The current time's last 6 digits", "A hash of the email"], 1,
                     "`secrets` is cryptographically secure; `random` and time-based codes can be predicted."),
            question("Why limit verification attempts per code?",
                     ["To save database space", "Without a limit, an attacker could try all 1,000,000 codes", "Email providers require it", "To make codes shorter"], 1,
                     "Five attempts against a million possibilities makes guessing practically impossible."),
            question("A sign-in request comes for an email address that has no account. What should the API answer?",
                     ["404 'No such user'", "The same 'a code is on its way' response as for real users", "500", "A list of similar emails"], 1,
                     "Identical responses stop attackers from discovering which addresses are registered."),
        ],
    ),
    "react-payments": lesson(
        "Never handle card numbers yourself. A hosted payment page, such as Stripe Checkout (PayPal and Razorpay offer the same idea), collects card details, handles 3-D Secure and wallets, and keeps you out of most PCI compliance scope. Your job is to create the payment session with prices from your server, and to fulfil orders only when a verified webhook says the payment succeeded.",
        [
            section(
                "Create a Checkout Session on the server",
                "The browser sends *what* to buy (product IDs and quantities, or an order ID); the server looks up the prices, because anything sent by the browser can be changed. Create the session with the secret key, which stays on the server, put your order ID in the metadata, and use an idempotency key so that a retried request can't create two sessions. Use test keys (`sk_test_...`) until you go live.",
                r'''
                # pip install stripe
                import os

                import stripe
                from fastapi import FastAPI, HTTPException
                from pydantic import BaseModel

                stripe.api_key = os.environ["STRIPE_SECRET_KEY"]        # sk_test_... ; never sent to the browser
                app = FastAPI()
                PRICES = {"kb-1": ("Mechanical keyboard", 8999), "ms-2": ("Wireless mouse", 2500)}   # from your database


                class CartItem(BaseModel):
                    product_id: str
                    quantity: int


                class CheckoutRequest(BaseModel):
                    order_id: str
                    items: list[CartItem]


                @app.post("/api/checkout")
                def create_checkout(body: CheckoutRequest) -> dict:
                    line_items = []
                    for item in body.items:
                        if item.product_id not in PRICES or not 1 <= item.quantity <= 10:
                            raise HTTPException(400, "Invalid cart")
                        name, unit_amount = PRICES[item.product_id]          # never trust prices from the browser
                        line_items.append({
                            "price_data": {"currency": "usd", "unit_amount": unit_amount, "product_data": {"name": name}},
                            "quantity": item.quantity,
                        })
                    session = stripe.checkout.Session.create(
                        mode="payment",
                        line_items=line_items,
                        success_url=f"https://shop.example.com/orders/{body.order_id}?paid=1",
                        cancel_url="https://shop.example.com/cart",
                        metadata={"order_id": body.order_id},
                        idempotency_key=f"checkout-{body.order_id}",          # a retry can't create a second session
                    )
                    return {"url": session.url}
                ''',
            ),
            section(
                "Fulfil orders from a verified webhook",
                "The redirect back to your site is not proof of payment: users can close the tab, and anyone can type the success URL. Stripe calls your webhook endpoint with events instead. Verify the `Stripe-Signature` header against the *raw* request body with your webhook secret, handle each event once (Stripe retries deliveries), check the amount, and only then mark the order paid and fulfil it.",
                r'''
                from fastapi import Request

                WEBHOOK_SECRET = os.environ["STRIPE_WEBHOOK_SECRET"]        # whsec_... from the dashboard or the CLI
                orders = {"order-42": {"status": "pending", "total_cents": 17998}}   # your orders table
                processed_events: set[str] = set()                         # a table with a unique event id in production


                @app.post("/api/stripe/webhook")
                async def stripe_webhook(request: Request) -> dict:
                    payload = await request.body()                         # the raw bytes are needed for the signature
                    try:
                        event = stripe.Webhook.construct_event(payload, request.headers.get("stripe-signature", ""), WEBHOOK_SECRET)
                    except (ValueError, stripe.SignatureVerificationError):
                        raise HTTPException(400, "Invalid webhook") from None
                    if event["id"] in processed_events:                    # Stripe retries: handle each event once
                        return {"ok": True}
                    if event["type"] in ("checkout.session.completed", "checkout.session.async_payment_succeeded"):
                        session = event["data"]["object"]
                        order = orders.get(session["metadata"]["order_id"])
                        if order and session["payment_status"] == "paid" and session["amount_total"] == order["total_cents"]:
                            order["status"] = "paid"                       # then: email a receipt, reserve stock...
                    processed_events.add(event["id"])
                    return {"ok": True}
                ''',
            ),
            section(
                "The React side, and testing payments",
                "The checkout button posts the order to your API and redirects the browser to the URL it returns. After payment, Stripe sends the user to your success URL; show 'Confirming payment…' there and poll your API until the webhook has marked the order paid. Test with Stripe's test cards and the Stripe CLI, which forwards webhooks to your laptop.",
                r'''
                import { useState } from 'react'

                interface CartItem { productId: string; quantity: number }

                export function CheckoutButton({ orderId, items }: { orderId: string; items: CartItem[] }) {
                  const [busy, setBusy] = useState(false)
                  const [error, setError] = useState('')

                  async function checkout() {
                    setBusy(true)
                    setError('')
                    try {
                      const response = await fetch('/api/checkout', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                          order_id: orderId,
                          items: items.map((i) => ({ product_id: i.productId, quantity: i.quantity })),
                        }),
                      })
                      if (!response.ok) throw new Error('Checkout is unavailable right now.')
                      const { url } = (await response.json()) as { url: string }
                      window.location.assign(url)                     // Stripe's hosted page collects the card
                    } catch (err) {
                      setError(err instanceof Error ? err.message : 'Checkout failed.')
                      setBusy(false)
                    }
                  }

                  return (
                    <>
                      <button onClick={checkout} disabled={busy || items.length === 0}>{busy ? 'Redirecting…' : 'Pay securely'}</button>
                      {error && <p role="alert">{error}</p>}
                    </>
                  )
                }

                // Local testing:
                //   stripe listen --forward-to localhost:8000/api/stripe/webhook   (prints the whsec_... secret)
                //   pay with card 4242 4242 4242 4242, any future expiry date and any CVC
                //   4000 0025 0000 3155 tests 3-D Secure; 4000 0000 0000 9995 is declined
                ''',
                "tsx",
            ),
        ],
        [
            "Use a hosted payment page; card numbers never touch your servers.",
            "Compute prices on the server from your own data; never trust amounts sent by the browser.",
            "Keep the secret key on the server, and use idempotency keys for requests that create payments.",
            "Fulfil orders only from webhooks whose signature you've verified against the raw body.",
            "Make webhook handling idempotent, because providers retry deliveries.",
        ],
        r'''
        import hashlib
        import hmac
        import json
        import time
        import uuid

        import stripe
        from fastapi import FastAPI, HTTPException, Request
        from fastapi.testclient import TestClient
        from pydantic import BaseModel

        WEBHOOK_SECRET = "whsec_test_only_secret_value"
        PRICES = {"kb-1": ("Mechanical keyboard", 8999), "ms-2": ("Wireless mouse", 2500)}
        orders: dict[str, dict] = {}
        processed_events: set[str] = set()
        created_sessions: list[dict] = []


        def create_stripe_session(**params) -> dict:
            """In production: stripe.checkout.Session.create(**params). Faked so the demo runs offline."""
            created_sessions.append(params)
            return {"id": "cs_test_123", "url": "https://checkout.stripe.com/c/pay/cs_test_123"}


        class Item(BaseModel):
            product_id: str
            quantity: int


        class NewOrder(BaseModel):
            items: list[Item]


        class Checkout(BaseModel):
            order_id: str


        app = FastAPI()


        @app.post("/api/orders", status_code=201)
        def create_order(body: NewOrder) -> dict:
            if not body.items or any(i.product_id not in PRICES or not 1 <= i.quantity <= 10 for i in body.items):
                raise HTTPException(400, "Invalid cart")
            order_id = f"order-{uuid.uuid4().hex[:8]}"
            total = sum(PRICES[i.product_id][1] * i.quantity for i in body.items)   # priced on the server
            orders[order_id] = {"items": body.items, "total_cents": total, "status": "pending", "fulfilled": 0}
            return {"order_id": order_id, "total_cents": total}


        @app.post("/api/checkout")
        def checkout(body: Checkout) -> dict:
            order = orders.get(body.order_id)
            if not order or order["status"] != "pending":
                raise HTTPException(404, "No pending order")
            session = create_stripe_session(
                mode="payment",
                line_items=[{"price_data": {"currency": "usd", "unit_amount": PRICES[i.product_id][1],
                                            "product_data": {"name": PRICES[i.product_id][0]}},
                             "quantity": i.quantity} for i in order["items"]],
                success_url=f"https://shop.example.com/orders/{body.order_id}?paid=1",
                cancel_url="https://shop.example.com/cart",
                metadata={"order_id": body.order_id},
                idempotency_key=f"checkout-{body.order_id}",
            )
            return {"url": session["url"]}


        @app.post("/api/stripe/webhook")
        async def webhook(request: Request) -> dict:
            payload = await request.body()
            try:
                event = stripe.Webhook.construct_event(payload, request.headers.get("stripe-signature", ""), WEBHOOK_SECRET)
            except (ValueError, stripe.SignatureVerificationError):
                raise HTTPException(400, "Invalid webhook") from None
            if event["id"] not in processed_events and event["type"] == "checkout.session.completed":
                session = event["data"]["object"]
                order = orders.get(session["metadata"]["order_id"])
                if order and session["payment_status"] == "paid" and session["amount_total"] == order["total_cents"]:
                    order["status"] = "paid"
                    order["fulfilled"] += 1                    # stands in for emailing a receipt, shipping...
            processed_events.add(event["id"])
            return {"ok": True}


        @app.get("/api/orders/{order_id}")
        def order_status(order_id: str) -> dict:
            order = orders[order_id]
            return {"status": order["status"], "total_cents": order["total_cents"], "fulfilled": order["fulfilled"]}


        def signed(payload: bytes) -> dict:
            """Sign a payload the way Stripe does, so the test exercises real signature verification."""
            timestamp = int(time.time())
            signature = hmac.new(WEBHOOK_SECRET.encode(), f"{timestamp}.".encode() + payload, hashlib.sha256).hexdigest()
            return {"stripe-signature": f"t={timestamp},v1={signature}"}


        client = TestClient(app)
        order = client.post("/api/orders", json={"items": [{"product_id": "kb-1", "quantity": 2}]}).json()
        assert order["total_cents"] == 17998
        assert client.post("/api/checkout", json={"order_id": order["order_id"]}).json()["url"].startswith("https://checkout.stripe.com/")
        assert created_sessions[0]["line_items"][0]["price_data"]["unit_amount"] == 8999      # server-side price

        event = json.dumps({
            "id": "evt_1", "object": "event", "type": "checkout.session.completed",
            "data": {"object": {"object": "checkout.session", "payment_status": "paid", "amount_total": 17998,
                                "metadata": {"order_id": order["order_id"]}}},
        }).encode()
        assert client.post("/api/stripe/webhook", content=event, headers={"stripe-signature": "t=1,v1=forged"}).status_code == 400
        assert client.post("/api/stripe/webhook", content=event, headers=signed(event)).status_code == 200
        assert client.post("/api/stripe/webhook", content=event, headers=signed(event)).status_code == 200   # a retry
        assert client.get(f"/api/orders/{order['order_id']}").json() == {"status": "paid", "total_cents": 17998, "fulfilled": 1}
        print("all checks passed")
        ''',
        [
            question("The browser sends `{ productId: 'kb-1', price: 1 }` to your checkout endpoint. What price should you charge?",
                     ["$0.01, as sent", "The price from your own database", "The average of both", "Ask the user to confirm"], 1,
                     "Request bodies can be edited by anyone; prices must come from server-side data."),
            question("When should you mark an order as paid?",
                     ["When the user lands on the success URL", "When a webhook with a valid signature reports a completed, paid session", "When the checkout button is clicked", "After 10 minutes"], 1,
                     "Only the verified webhook proves the payment; success URLs can be visited by anyone."),
            question("Why must webhook handling be idempotent?",
                     ["For speed", "Providers retry deliveries, so the same event can arrive several times", "To avoid signature checks", "Webhooks are sent only once"], 1,
                     "Without idempotency, a retried event could ship an order or send a receipt twice."),
        ],
    ),
    # ------------------------------------------------------------------ Advanced React
    "react-performance": lesson(
        "React is fast by default, but large apps slow down through needless re-renders, big JavaScript bundles and thousands of DOM nodes. Measure with the React DevTools Profiler first, then apply the fix that matches the problem.",
        [
            section(
                "Why components re-render",
                "A component re-renders when its state changes, when its parent re-renders, or when a context it reads changes. Re-rendering isn't a bug, because React only touches the DOM where the output changed; it's a problem only when renders are expensive or very frequent. The fixes, from simplest to most involved:\n\n"
                "1. Move state down into the component that needs it.\n"
                "2. Pass expensive parts in as `children`, so they aren't re-created when the wrapper's state changes.\n"
                "3. Wrap pure, expensive components in `memo`, and keep their props stable.\n"
                "4. Let the React Compiler add memoisation automatically at build time.",
                r'''
                import { memo, useState, type ReactNode } from 'react'

                // Typing in the search box used to re-render the whole dashboard, chart included.
                // Moving the state into SearchBox means a keystroke re-renders only SearchBox.
                function SearchBox() {
                  const [query, setQuery] = useState('')
                  return <input aria-label="Search" value={query} onChange={(e) => setQuery(e.target.value)} />
                }

                const SalesChart = memo(function SalesChart({ points }: { points: number[] }) {
                  return <svg aria-label={`Chart of ${points.length} points`} />      // imagine an expensive render
                })

                export function Dashboard({ points, sidebar }: { points: number[]; sidebar: ReactNode }) {
                  return (
                    <div className="dashboard">
                      <SearchBox />
                      <SalesChart points={points} />
                      <aside>{sidebar}</aside>
                    </div>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Code splitting with lazy and Suspense",
                "A large bundle slows the first load, especially on phones. `lazy(() => import('./AdminPage'))` moves a component into its own file (a chunk) that's downloaded the first time it renders, and `Suspense` shows a fallback in the meantime. Split by route, and by heavy features that most users never open, such as editors, charts and admin pages.",
                r'''
                // AdminPage.tsx
                export default function AdminPage() {
                  return <h1>Admin</h1>
                }

                // App.tsx
                import { lazy, Suspense, useState } from 'react'

                const AdminPage = lazy(() => import('./AdminPage'))        // a separate chunk, loaded on demand

                export function App() {
                  const [showAdmin, setShowAdmin] = useState(false)
                  return (
                    <>
                      <button onClick={() => setShowAdmin(true)}>Open admin</button>
                      {showAdmin && (
                        <Suspense fallback={<p>Loading admin…</p>}>
                          <AdminPage />
                        </Suspense>
                      )}
                    </>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Virtualise long lists",
                "Rendering 10,000 rows creates 10,000 DOM nodes, even though only about 20 fit on screen. *Windowing* (virtualisation) renders only the visible rows plus a small buffer, positioned inside a spacer as tall as the whole list. Libraries such as TanStack Virtual and react-window do this for you; the core calculation is short.",
                r'''
                import { useState } from 'react'

                export function VirtualList({ items, rowHeight = 32, height = 320 }: { items: string[]; rowHeight?: number; height?: number }) {
                  const [scrollTop, setScrollTop] = useState(0)
                  const overscan = 5
                  const first = Math.max(0, Math.floor(scrollTop / rowHeight) - overscan)
                  const last = Math.min(items.length, Math.ceil((scrollTop + height) / rowHeight) + overscan)

                  return (
                    <div style={{ height, overflowY: 'auto' }} onScroll={(e) => setScrollTop(e.currentTarget.scrollTop)}>
                      <div style={{ height: items.length * rowHeight, position: 'relative' }}>
                        {items.slice(first, last).map((item, i) => (
                          <div key={first + i} style={{ position: 'absolute', top: (first + i) * rowHeight, height: rowHeight }}>
                            {item}
                          </div>
                        ))}
                      </div>
                    </div>
                  )
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Profile first with the React DevTools Profiler; don't optimise blindly.",
            "Move state down and pass expensive parts as `children` before reaching for `memo`.",
            "`memo` needs stable props; the React Compiler can memoise automatically.",
            "Split rarely used code with `lazy` and `Suspense`.",
            "Virtualise long lists so that only visible rows are in the DOM.",
        ],
        r'''
        // VirtualList.tsx
        import { useState } from 'react'

        export function visibleRange(scrollTop: number, rowHeight: number, height: number, count: number, overscan = 5) {
          const first = Math.max(0, Math.floor(scrollTop / rowHeight) - overscan)
          const last = Math.min(count, Math.ceil((scrollTop + height) / rowHeight) + overscan)
          return { first, last }
        }

        export function VirtualList({ items, rowHeight = 32, height = 320 }: { items: string[]; rowHeight?: number; height?: number }) {
          const [scrollTop, setScrollTop] = useState(0)
          const { first, last } = visibleRange(scrollTop, rowHeight, height, items.length)
          return (
            <div data-testid="scroller" style={{ height, overflowY: 'auto' }} onScroll={(e) => setScrollTop(e.currentTarget.scrollTop)}>
              <div style={{ height: items.length * rowHeight, position: 'relative' }}>
                {items.slice(first, last).map((item, i) => (
                  <div key={first + i} data-row style={{ position: 'absolute', top: (first + i) * rowHeight, height: rowHeight }}>
                    {item}
                  </div>
                ))}
              </div>
            </div>
          )
        }

        // VirtualList.test.tsx
        import { fireEvent, render, screen } from '@testing-library/react'
        import { expect, it } from 'vitest'
        import { VirtualList, visibleRange } from './VirtualList'

        const items = Array.from({ length: 10_000 }, (_, i) => `Row ${i}`)

        it('computes a small window around the scroll position', () => {
          expect(visibleRange(0, 32, 320, 10_000)).toEqual({ first: 0, last: 15 })
          expect(visibleRange(32 * 5000, 32, 320, 10_000)).toEqual({ first: 4995, last: 5015 })
          expect(visibleRange(32 * 9999, 32, 320, 10_000).last).toBe(10_000)        // never past the end
        })

        it('renders only the visible rows, and follows scrolling', () => {
          const { container } = render(<VirtualList items={items} />)
          expect(container.querySelectorAll('[data-row]').length).toBe(15)           // not 10,000
          fireEvent.scroll(screen.getByTestId('scroller'), { target: { scrollTop: 32 * 5000 } })
          expect(screen.getByText('Row 5000')).toBeInTheDocument()
          expect(screen.queryByText('Row 0')).not.toBeInTheDocument()
        })
        ''',
        [
            question("Typing in a search box re-renders a slow chart on the same page. What's the simplest first fix?",
                     ["Rewrite the chart in canvas", "Move the search state down into the search box component", "Add `useMemo` everywhere", "Disable StrictMode"], 1,
                     "If the state lives only where it's used, the chart's parent no longer re-renders on every keystroke."),
            question("What does `lazy(() => import('./Editor'))` change?",
                     ["The editor renders faster", "The editor's code is split into a separate chunk, downloaded when it first renders", "The editor never loads", "It caches the editor's state"], 1,
                     "Code splitting keeps rarely used code out of the initial bundle; `Suspense` covers the loading moment."),
            question("A list of 10,000 rows scrolls slowly. Which technique addresses the cause?",
                     ["Adding keys", "Virtualisation: rendering only the visible rows", "Using `var` instead of `const`", "Wrapping the list in `StrictMode`"], 1,
                     "The cost is the number of DOM nodes; windowing keeps it to roughly what fits on screen."),
        ],
        "tsx",
    ),
    "react-patterns": lesson(
        "As a codebase grows, a few patterns keep components flexible and robust: compound components share implicit state, portals render outside their parent's DOM, error boundaries contain crashes, and refs expose imperative handles when you truly need them.",
        [
            section(
                "Compound components",
                "Some components only make sense together, such as tabs, menus and accordions. A compound component shares state through a private context, so users compose the pieces freely (`<Tabs><TabList><Tab/></TabList><TabPanel/></Tabs>`) instead of passing a huge configuration object. Include the ARIA roles and attributes, so assistive technology understands the widget.",
                r'''
                import { createContext, useContext, useId, useState, type ReactNode } from 'react'

                const TabsContext = createContext<{ active: string; setActive: (v: string) => void; baseId: string } | null>(null)

                function useTabs() {
                  const ctx = useContext(TabsContext)
                  if (!ctx) throw new Error('Tab components must be used inside <Tabs>')
                  return ctx
                }

                export function Tabs({ defaultValue, children }: { defaultValue: string; children: ReactNode }) {
                  const [active, setActive] = useState(defaultValue)
                  const baseId = useId()                          // unique, SSR-safe ids for ARIA links
                  return <TabsContext value={{ active, setActive, baseId }}>{children}</TabsContext>
                }

                export function TabList({ children }: { children: ReactNode }) {
                  return <div role="tablist">{children}</div>
                }

                export function Tab({ value, children }: { value: string; children: ReactNode }) {
                  const { active, setActive, baseId } = useTabs()
                  return (
                    <button role="tab" id={`${baseId}-tab-${value}`} aria-selected={active === value}
                            aria-controls={`${baseId}-panel-${value}`} onClick={() => setActive(value)}>
                      {children}
                    </button>
                  )
                }

                export function TabPanel({ value, children }: { value: string; children: ReactNode }) {
                  const { active, baseId } = useTabs()
                  if (active !== value) return null
                  return <div role="tabpanel" id={`${baseId}-panel-${value}`} aria-labelledby={`${baseId}-tab-${value}`}>{children}</div>
                }
                ''',
                "tsx",
            ),
            section(
                "Portals and modals",
                "`createPortal(children, document.body)` renders elements into another part of the DOM, so a modal escapes parents with `overflow: hidden` or a lower stacking context, while staying in the React tree (context and events still work). An accessible modal moves focus into itself, closes on Escape, and gives focus back to where it was when it closes. The native `<dialog>` element with `showModal()` provides much of this built in.",
                r'''
                import { useEffect, useRef, type ReactNode } from 'react'
                import { createPortal } from 'react-dom'

                export function Modal({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
                  const closeRef = useRef<HTMLButtonElement>(null)

                  useEffect(() => {
                    const previous = document.activeElement as HTMLElement | null
                    closeRef.current?.focus()                                // move focus into the dialog
                    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
                    document.addEventListener('keydown', onKey)
                    return () => {
                      document.removeEventListener('keydown', onKey)
                      previous?.focus()                                      // give focus back when it closes
                    }
                  }, [onClose])

                  return createPortal(
                    <div className="backdrop" onClick={onClose}>
                      <div role="dialog" aria-modal="true" aria-label={title} onClick={(e) => e.stopPropagation()}>
                        <h2>{title}</h2>
                        {children}
                        <button ref={closeRef} onClick={onClose}>Close</button>
                      </div>
                    </div>,
                    document.body,
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Error boundaries and refs",
                "An error during rendering unmounts the whole app, unless an *error boundary* above the failing component catches it and shows a fallback. Error boundaries are still class components (or use the `react-error-boundary` package); place them around independent widgets and routes, and report errors to your monitoring service.\n\n"
                "Since React 19, `ref` is an ordinary prop for function components, so `forwardRef` is no longer needed. `useImperativeHandle` lets a component expose a small, deliberate API (such as `play()` and `pause()`) instead of its whole DOM node.",
                r'''
                import { Component, useImperativeHandle, useRef, type ErrorInfo, type ReactNode, type Ref } from 'react'

                export class ErrorBoundary extends Component<{ fallback: ReactNode; children: ReactNode }, { failed: boolean }> {
                  state = { failed: false }

                  static getDerivedStateFromError() {
                    return { failed: true }
                  }

                  componentDidCatch(error: Error, info: ErrorInfo) {
                    console.error('Widget crashed', error, info.componentStack)   // send to your error tracker
                  }

                  render() {
                    return this.state.failed ? this.props.fallback : this.props.children
                  }
                }

                export interface PlayerHandle { play: () => void; pause: () => void }

                export function VideoPlayer({ src, ref }: { src: string; ref?: Ref<PlayerHandle> }) {
                  const videoRef = useRef<HTMLVideoElement>(null)
                  useImperativeHandle(ref, () => ({
                    play: () => void videoRef.current?.play(),
                    pause: () => videoRef.current?.pause(),
                  }))
                  return <video ref={videoRef} src={src} />
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Compound components share state through a private context and compose freely.",
            "Portals render elsewhere in the DOM while staying in the React tree.",
            "Accessible modals manage focus, close on Escape and restore focus.",
            "Error boundaries catch render errors and show a fallback instead of a blank page.",
            "In React 19, `ref` is a normal prop; expose small APIs with `useImperativeHandle`.",
        ],
        r'''
        // patterns.tsx
        import { Component, createContext, useContext, useEffect, useState, type ReactNode } from 'react'
        import { createPortal } from 'react-dom'

        const TabsContext = createContext<{ active: string; setActive: (v: string) => void } | null>(null)

        export function Tabs({ defaultValue, children }: { defaultValue: string; children: ReactNode }) {
          const [active, setActive] = useState(defaultValue)
          return <TabsContext value={{ active, setActive }}>{children}</TabsContext>
        }

        function useTabs() {
          const ctx = useContext(TabsContext)
          if (!ctx) throw new Error('Tab components must be used inside <Tabs>')
          return ctx
        }

        export function Tab({ value, children }: { value: string; children: ReactNode }) {
          const { active, setActive } = useTabs()
          return <button role="tab" aria-selected={active === value} onClick={() => setActive(value)}>{children}</button>
        }

        export function TabPanel({ value, children }: { value: string; children: ReactNode }) {
          return useTabs().active === value ? <div role="tabpanel">{children}</div> : null
        }

        export function Modal({ title, onClose, children }: { title: string; onClose: () => void; children: ReactNode }) {
          useEffect(() => {
            const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
            document.addEventListener('keydown', onKey)
            return () => document.removeEventListener('keydown', onKey)
          }, [onClose])
          return createPortal(<div role="dialog" aria-modal="true" aria-label={title}>{children}</div>, document.body)
        }

        export class ErrorBoundary extends Component<{ fallback: ReactNode; children: ReactNode }, { failed: boolean }> {
          state = { failed: false }
          static getDerivedStateFromError() {
            return { failed: true }
          }
          render() {
            return this.state.failed ? this.props.fallback : this.props.children
          }
        }

        // patterns.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { expect, it, vi } from 'vitest'
        import { ErrorBoundary, Modal, Tab, TabPanel, Tabs } from './patterns'

        it('switches tabs', async () => {
          render(
            <Tabs defaultValue="details">
              <div role="tablist"><Tab value="details">Details</Tab><Tab value="reviews">Reviews</Tab></div>
              <TabPanel value="details">Specs here</TabPanel>
              <TabPanel value="reviews">4.8 stars</TabPanel>
            </Tabs>,
          )
          await userEvent.setup().click(screen.getByRole('tab', { name: 'Reviews' }))
          expect(screen.getByRole('tab', { name: 'Reviews' })).toHaveAttribute('aria-selected', 'true')
          expect(screen.getByRole('tabpanel')).toHaveTextContent('4.8 stars')
        })

        it('renders the modal into document.body and closes on Escape', async () => {
          const onClose = vi.fn()
          const { container } = render(<div style={{ overflow: 'hidden' }}><Modal title="Cart" onClose={onClose}>3 items</Modal></div>)
          const dialog = screen.getByRole('dialog', { name: 'Cart' })
          expect(container.contains(dialog)).toBe(false)              // portalled out of the parent
          await userEvent.setup().keyboard('{Escape}')
          expect(onClose).toHaveBeenCalledTimes(1)
        })

        it('shows a fallback instead of crashing the page', () => {
          const quiet = vi.spyOn(console, 'error').mockImplementation(() => {})
          function Broken(): never { throw new Error('boom') }
          render(<ErrorBoundary fallback={<p>This widget is unavailable.</p>}><Broken /></ErrorBoundary>)
          expect(screen.getByText('This widget is unavailable.')).toBeInTheDocument()
          quiet.mockRestore()
        })
        ''',
        [
            question("What's the main benefit of a compound component such as `<Tabs><Tab/><TabPanel/></Tabs>`?",
                     ["Faster rendering", "Users compose the parts freely while state is shared implicitly through context", "It avoids hooks", "It works without JavaScript"], 1,
                     "The parent owns the state, and the children read it from context, so the markup stays flexible."),
            question("Why render a modal through a portal?",
                     ["To make it load faster", "To escape parents with overflow or stacking that would clip it, while keeping it in the React tree", "Portals are required for forms", "To prevent re-renders"], 1,
                     "The DOM position changes; React context and event propagation still follow the component tree."),
            question("What does an error boundary catch?",
                     ["Errors in event handlers", "Errors thrown while rendering its child components", "Network errors", "Syntax errors at build time"], 1,
                     "Errors in event handlers and async code must be handled with try/catch; boundaries catch render-time errors."),
        ],
        "tsx",
    ),
    "react-concurrent": lesson(
        "React 18 and 19 can prepare a new version of the UI in the background and interrupt less urgent work. Transitions keep typing responsive during heavy updates, Suspense coordinates loading states, and React 19's actions handle pending states, errors and optimistic updates for forms.",
        [
            section(
                "useTransition and useDeferredValue",
                "Some updates are urgent (the characters you type) and some aren't (re-filtering a huge list). `useDeferredValue(query)` gives you a copy of a value that lags behind during heavy rendering, so the input stays responsive while the list catches up. `startTransition(() => setX(...))` marks an update as non-urgent and gives you `isPending` to show progress. Both need the slow part to be memoised so that it can be skipped while typing.",
                r'''
                import { memo, useDeferredValue, useState, useTransition } from 'react'

                const ProductResults = memo(function ProductResults({ query }: { query: string }) {
                  const items = Array.from({ length: 5000 }, (_, i) => `Product ${i}`).filter((p) => p.includes(query))
                  return <ul>{items.slice(0, 200).map((p) => <li key={p}>{p}</li>)}</ul>
                })

                export function Search() {
                  const [query, setQuery] = useState('')
                  const deferredQuery = useDeferredValue(query)       // the list lags behind; the input never does
                  const stale = query !== deferredQuery
                  return (
                    <>
                      <input aria-label="Search" value={query} onChange={(e) => setQuery(e.target.value)} />
                      <div style={{ opacity: stale ? 0.5 : 1 }}><ProductResults query={deferredQuery} /></div>
                    </>
                  )
                }

                export function CategoryTabs({ onSelect }: { onSelect: (category: string) => void }) {
                  const [isPending, startTransition] = useTransition()
                  return (
                    <div aria-busy={isPending}>
                      {['books', 'tech', 'games'].map((c) => (
                        <button key={c} onClick={() => startTransition(() => onSelect(c))}>{c}</button>
                      ))}
                    </div>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Suspense and use()",
                "A component can *suspend* while it waits for data, and the nearest `Suspense` boundary shows its fallback. React 19's `use(promise)` reads a promise's value inside render and suspends until it resolves. Create the promise outside the component that reads it (in a router loader, a cache or a Server Component), otherwise every render would start a new request.",
                r'''
                import { Suspense, use } from 'react'

                interface Review { id: string; text: string }

                function Reviews({ reviewsPromise }: { reviewsPromise: Promise<Review[]> }) {
                  const reviews = use(reviewsPromise)                 // suspends until the promise resolves
                  return <ul>{reviews.map((r) => <li key={r.id}>{r.text}</li>)}</ul>
                }

                export function ProductReviews({ reviewsPromise }: { reviewsPromise: Promise<Review[]> }) {
                  return (
                    <Suspense fallback={<p>Loading reviews…</p>}>
                      <Reviews reviewsPromise={reviewsPromise} />
                    </Suspense>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Actions: useActionState, useFormStatus and useOptimistic",
                "In React 19, a form's `action` can be an async function. `useActionState` runs it, tracks whether it's pending and keeps whatever it returns (such as an error message). `useFormStatus` lets a button inside the form read the pending state, and `useOptimistic` shows the expected result immediately, rolling back automatically when the action finishes.",
                r'''
                import { useActionState, useOptimistic } from 'react'
                import { useFormStatus } from 'react-dom'

                interface Review { id: string; text: string; pending?: boolean }

                function SubmitButton() {
                  const { pending } = useFormStatus()                 // reads the enclosing <form>'s status
                  return <button disabled={pending}>{pending ? 'Posting…' : 'Post review'}</button>
                }

                // `reviews` comes from the parent, which adds each saved review to it (for example by refetching).
                export function ReviewForm({ reviews, save }: { reviews: Review[]; save: (text: string) => Promise<void> }) {
                  const [optimistic, addOptimistic] = useOptimistic(reviews, (current: Review[], text: string) =>
                    [...current, { id: 'pending', text, pending: true }])

                  const [error, submit] = useActionState(async (_previous: string | null, form: FormData) => {
                    const text = String(form.get('text') ?? '').trim()
                    if (text.length < 3) return 'Write at least 3 characters.'
                    addOptimistic(text)                              // visible at once; removed when the action ends
                    try {
                      await save(text)
                      return null
                    } catch {
                      return 'Could not post your review.'
                    }
                  }, null)

                  return (
                    <form action={submit}>
                      <ul>{optimistic.map((r) => <li key={r.id} style={{ opacity: r.pending ? 0.5 : 1 }}>{r.text}</li>)}</ul>
                      <textarea name="text" aria-label="Review" />
                      {error && <p role="alert">{error}</p>}
                      <SubmitButton />
                    </form>
                  )
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Transitions mark updates as non-urgent so that typing and clicking stay responsive.",
            "`useDeferredValue` lets an expensive part of the UI lag behind a fast-changing value.",
            "`Suspense` shows a fallback while children wait; `use(promise)` reads data and suspends.",
            "Create promises outside the components that `use` them.",
            "React 19 actions: `useActionState` for results and pending state, `useFormStatus` for buttons, `useOptimistic` for instant feedback.",
        ],
        r'''
        // Reviews.tsx
        import { useActionState, useOptimistic, useState } from 'react'
        import { useFormStatus } from 'react-dom'

        export interface Review { id: string; text: string; pending?: boolean }

        function SubmitButton() {
          const { pending } = useFormStatus()
          return <button disabled={pending}>{pending ? 'Posting…' : 'Post review'}</button>
        }

        export function Reviews({ initial, save }: { initial: Review[]; save: (text: string) => Promise<Review> }) {
          const [reviews, setReviews] = useState(initial)
          const [optimistic, addOptimistic] = useOptimistic(reviews, (current: Review[], text: string) =>
            [...current, { id: `pending-${current.length}`, text, pending: true }])

          const [error, submit] = useActionState(async (_previous: string | null, form: FormData) => {
            const text = String(form.get('text') ?? '').trim()
            if (text.length < 3) return 'Write at least 3 characters.'
            addOptimistic(text)
            try {
              const saved = await save(text)
              setReviews((current) => [...current, saved])
              return null
            } catch {
              return 'Could not post your review. Please try again.'
            }
          }, null)

          return (
            <form action={submit}>
              <ul>{optimistic.map((r) => <li key={r.id} aria-busy={r.pending}>{r.text}</li>)}</ul>
              <label htmlFor="review">Your review</label>
              <textarea id="review" name="text" />
              {error && <p role="alert">{error}</p>}
              <SubmitButton />
            </form>
          )
        }

        // Reviews.test.tsx
        import { act, render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { expect, it, vi } from 'vitest'
        import { Reviews, type Review } from './Reviews'

        it('validates, shows the review optimistically, then keeps the saved one', async () => {
          const user = userEvent.setup()
          let finishSave: () => void = () => {}
          const save = vi.fn((text: string) => new Promise<Review>((resolve) => {
            finishSave = () => resolve({ id: 'r2', text })
          }))
          render(<Reviews initial={[{ id: 'r1', text: 'Solid keyboard' }]} save={save} />)
          const box = screen.getByLabelText('Your review')

          await user.type(box, 'ok')
          await user.click(screen.getByRole('button', { name: 'Post review' }))
          expect(await screen.findByRole('alert')).toHaveTextContent('Write at least 3 characters.')

          await user.clear(box)
          await user.type(box, 'Great keyboard')
          await user.click(screen.getByRole('button', { name: 'Post review' }))
          expect(await screen.findByText('Great keyboard')).toHaveAttribute('aria-busy', 'true')     // optimistic
          expect(screen.getByRole('button', { name: 'Posting…' })).toBeDisabled()

          await act(async () => finishSave())
          expect(screen.getByText('Great keyboard')).not.toHaveAttribute('aria-busy', 'true')      // saved
          expect(screen.getAllByRole('listitem')).toHaveLength(2)
        })

        it('rolls the optimistic review back when saving fails', async () => {
          const user = userEvent.setup()
          const save = vi.fn(async (): Promise<Review> => { throw new Error('offline') })
          render(<Reviews initial={[]} save={save} />)
          await user.type(screen.getByLabelText('Your review'), 'Lovely mouse')
          await user.click(screen.getByRole('button', { name: 'Post review' }))
          expect(await screen.findByRole('alert')).toHaveTextContent('Could not post your review')
          expect(screen.queryByText('Lovely mouse')).not.toBeInTheDocument()
        })
        ''',
        [
            question("What does `useDeferredValue(query)` do while the user types quickly?",
                     ["Blocks typing until the list renders", "Returns a value that lags behind, so the input stays responsive while the expensive list catches up", "Debounces network requests", "Caches the query in localStorage"], 1,
                     "React renders the urgent update (the input) first and the deferred one when it can."),
            question("Where should the promise passed to `use(promise)` be created?",
                     ["Inside the component that calls `use`, during render", "Outside it, for example in a loader, a cache or a Server Component", "In a useEffect", "In a global variable that never changes"], 1,
                     "Creating it during render would start a new request on every render and never settle."),
            question("What does `useOptimistic` give you?",
                     ["Faster network requests", "A temporary state showing the expected result while an action is in progress, reverted when it ends", "Automatic retries", "Server-side rendering"], 1,
                     "The UI responds instantly, and the real state takes over when the action completes or fails."),
        ],
        "tsx",
    ),
    "react-nextjs": lesson(
        "A client-only React app downloads JavaScript before it can show anything, which hurts first load and search engines. Frameworks such as Next.js render on the server: React Server Components run only on the server (they can read the database directly and send no JavaScript), Client Components add interactivity, and Server Actions handle changes without hand-written API routes.",
        [
            section(
                "Rendering strategies",
                "- **Client-side rendering** (a Vite single-page app): an empty HTML page, then JavaScript loads, fetches data and renders. Simple to host; slow first paint and weak SEO.\n"
                "- **Server-side rendering (SSR)**: the server renders HTML for each request; the browser shows it immediately, then *hydrates* it to make it interactive.\n"
                "- **Static generation (SSG)** and **incremental static regeneration (ISR)**: HTML built at deploy time, or refreshed periodically, and served from a CDN. Ideal for product and marketing pages.\n"
                "- **React Server Components (RSC)**: components that run only on the server. Their code never ships to the browser; only their rendered output does. **Streaming** sends parts of the page as they become ready.",
                r'''
                Client-side rendering:  empty HTML -> download JS -> fetch data -> render          (slow first paint)
                Server-side rendering:  server renders HTML per request -> browser shows it -> hydrate
                Static generation:      HTML built at deploy time (or revalidated) -> served from a CDN
                Server Components:      run on the server only; send their output, not their code
                ''',
                "text",
            ),
            section(
                "Server and Client Components",
                "In the Next.js App Router, every component is a Server Component unless its file starts with `'use client'`. Server Components can be `async`, read the database or call internal services directly, and keep secrets on the server. Client Components handle interactivity (state, effects, event handlers) and are rendered as islands inside the server-rendered page. Keep the `'use client'` boundary as low in the tree as possible.",
                r'''
                // app/products/[id]/page.tsx  (a Server Component: runs only on the server)
                import { notFound } from 'next/navigation'
                import { AddToCartButton } from './AddToCartButton'
                import { db } from '@/lib/db'

                export const revalidate = 3600                              // re-generate this page at most hourly

                export async function generateStaticParams() {             // pre-render popular products at build time
                  const products = await db.product.findMany({ select: { id: true }, take: 100 })
                  return products.map((p) => ({ id: p.id }))
                }

                export default async function ProductPage({ params }: { params: Promise<{ id: string }> }) {
                  const { id } = await params
                  const product = await db.product.findUnique({ where: { id } })   // direct database access
                  if (!product) notFound()
                  return (
                    <main>
                      <h1>{product.name}</h1>
                      <p>${(product.priceCents / 100).toFixed(2)}</p>
                      <AddToCartButton productId={product.id} />
                    </main>
                  )
                }

                // app/products/[id]/AddToCartButton.tsx
                'use client'                                               // this component ships to the browser
                import { useState } from 'react'

                export function AddToCartButton({ productId }: { productId: string }) {
                  const [added, setAdded] = useState(false)
                  return <button onClick={() => setAdded(true)} data-product={productId}>{added ? 'Added ✓' : 'Add to cart'}</button>
                }
                ''',
                "tsx",
            ),
            section(
                "Server Actions and caching",
                "A Server Action is an async function marked `'use server'` that the browser can call, typically as a form's `action`. It runs on the server, so it can write to the database and then refresh cached pages with `revalidatePath`. Treat every action as a public API endpoint: validate its input and check that the user is allowed to do what it does.",
                r'''
                // app/newsletter/actions.ts
                'use server'
                import { revalidatePath } from 'next/cache'
                import { z } from 'zod'
                import { db } from '@/lib/db'

                const schema = z.object({ email: z.email() })

                export async function subscribe(_previous: string | null, form: FormData): Promise<string | null> {
                  const parsed = schema.safeParse({ email: form.get('email') })   // actions are public endpoints: validate
                  if (!parsed.success) return 'Enter a valid email address.'
                  await db.subscriber.upsert({ where: { email: parsed.data.email }, create: parsed.data, update: {} })
                  revalidatePath('/newsletter')
                  return null
                }

                // app/newsletter/NewsletterForm.tsx
                'use client'
                import { useActionState } from 'react'
                import { subscribe } from './actions'

                export function NewsletterForm() {
                  const [error, action, pending] = useActionState(subscribe, null)
                  return (
                    <form action={action}>
                      <input name="email" type="email" aria-label="Email" required />
                      <button disabled={pending}>Subscribe</button>
                      {error && <p role="alert">{error}</p>}
                    </form>
                  )
                }
                ''',
                "tsx",
            ),
        ],
        [
            "Server rendering and static generation show content sooner and help SEO compared with client-only rendering.",
            "Server Components run only on the server: they can read data directly and ship no JavaScript.",
            "Mark interactive components with `'use client'`, as low in the tree as possible.",
            "Server Actions handle mutations; validate their input and authorise every call.",
            "Use static generation with revalidation for pages that most visitors see the same way.",
        ],
        r'''
        // lib/cart.ts  (a cart kept in a signed cookie in a real app; plain JSON here)
        export interface CartLine { productId: string; qty: number }
        export const parseCart = (raw: string | undefined): CartLine[] => (raw ? (JSON.parse(raw) as CartLine[]) : [])

        // app/cart/actions.ts
        'use server'
        import { cookies } from 'next/headers'
        import { revalidatePath } from 'next/cache'
        import { db } from '@/lib/db'
        import { parseCart } from '@/lib/cart'

        export async function addToCart(productId: string): Promise<{ count: number } | { error: string }> {
          const product = await db.product.findUnique({ where: { id: productId } })   // never trust the client's id
          if (!product) return { error: 'That product is no longer available.' }
          const jar = await cookies()
          const lines = parseCart(jar.get('cart')?.value)
          const line = lines.find((l) => l.productId === productId)
          if (line) line.qty += 1
          else lines.push({ productId, qty: 1 })
          jar.set('cart', JSON.stringify(lines), { httpOnly: true, secure: true, sameSite: 'lax', path: '/' })
          revalidatePath('/cart')
          return { count: lines.reduce((n, l) => n + l.qty, 0) }
        }

        // app/products/[id]/AddToCartButton.tsx
        'use client'
        import { useState, useTransition } from 'react'
        import { addToCart } from '@/app/cart/actions'

        export function AddToCartButton({ productId }: { productId: string }) {
          const [isPending, startTransition] = useTransition()
          const [message, setMessage] = useState('')
          return (
            <>
              <button disabled={isPending} onClick={() => startTransition(async () => {
                const result = await addToCart(productId)                 // runs on the server
                setMessage('error' in result ? result.error : `In your cart: ${result.count}`)
              })}>
                {isPending ? 'Adding…' : 'Add to cart'}
              </button>
              <p aria-live="polite">{message}</p>
            </>
          )
        }

        // app/products/[id]/page.tsx
        import { notFound } from 'next/navigation'
        import { db } from '@/lib/db'
        import { AddToCartButton } from './AddToCartButton'

        export const revalidate = 3600

        export async function generateStaticParams() {
          const products = await db.product.findMany({ select: { id: true }, take: 100 })
          return products.map((p) => ({ id: p.id }))
        }

        export default async function ProductPage({ params }: { params: Promise<{ id: string }> }) {
          const { id } = await params
          const product = await db.product.findUnique({ where: { id } })
          if (!product) notFound()
          return (
            <main>
              <h1>{product.name}</h1>
              <p>${(product.priceCents / 100).toFixed(2)}</p>
              <AddToCartButton productId={product.id} />
            </main>
          )
        }
        ''',
        [
            question("What is special about a React Server Component?",
                     ["It runs in a Web Worker", "It runs only on the server; its code isn't sent to the browser, only its rendered output", "It can't render HTML", "It must use class syntax"], 1,
                     "That's why it can read databases and secrets directly and adds no JavaScript to the bundle."),
            question("A component uses `useState` and `onClick`. What must its file start with in the App Router?",
                     ["`'use server'`", "`'use client'`", "`export const dynamic`", "Nothing"], 1,
                     "Interactivity needs the browser, so it must be a Client Component."),
            question("Why validate input inside a Server Action even though the form validates it too?",
                     ["Actions run twice", "Server Actions are public endpoints that anyone can call with any data", "TypeScript requires it", "To make it faster"], 1,
                     "Client checks can be bypassed; the server must validate and authorise every call."),
        ],
        "tsx",
    ),
    # ------------------------------------------------------------------ Test and ship
    "react-testing": lesson(
        "Good React tests interact with the UI the way users do: they find elements by role and label, type and click, then check what appears. Vitest runs them fast, Testing Library provides the queries, MSW mocks the network at its boundary, and a few end-to-end tests cover the critical paths in a real browser.",
        [
            section(
                "Set up Vitest and Testing Library",
                "Install `vitest`, `jsdom`, `@testing-library/react`, `@testing-library/user-event` and `@testing-library/jest-dom`. Configure Vitest to use the jsdom environment and a setup file that adds DOM matchers such as `toBeInTheDocument()` and cleans up after each test. Then `npx vitest` runs tests in watch mode.",
                r'''
                // vite.config.ts
                import { defineConfig } from 'vitest/config'
                import react from '@vitejs/plugin-react'

                export default defineConfig({
                  plugins: [react()],
                  test: {
                    environment: 'jsdom',
                    setupFiles: ['./src/test/setup.ts'],
                  },
                })

                // src/test/setup.ts
                import '@testing-library/jest-dom/vitest'      // toBeInTheDocument(), toHaveTextContent(), ...
                import { cleanup } from '@testing-library/react'
                import { afterEach } from 'vitest'

                afterEach(() => cleanup())
                ''',
                "typescript",
            ),
            section(
                "Query and interact like a user",
                "Prefer queries that reflect how people find things: `getByRole` (with an accessible name), then `getByLabelText`, then `getByText`; use `getByTestId` only as a last resort. `userEvent` simulates real typing and clicking. Use `findBy...` to wait for something to appear, and `queryBy...` to assert that something is absent. If a query is hard to write, the UI is often hard to use with assistive technology too.",
                r'''
                // Newsletter.test.tsx
                import { render, screen } from '@testing-library/react'
                import userEvent from '@testing-library/user-event'
                import { useState } from 'react'
                import { expect, it } from 'vitest'

                function Newsletter() {
                  const [done, setDone] = useState(false)
                  if (done) return <p role="status">Thanks for subscribing!</p>
                  return (
                    <form onSubmit={(e) => { e.preventDefault(); setDone(true) }}>
                      <label htmlFor="nl-email">Email</label>
                      <input id="nl-email" type="email" required />
                      <button>Subscribe</button>
                    </form>
                  )
                }

                it('subscribes a user', async () => {
                  const user = userEvent.setup()
                  render(<Newsletter />)
                  await user.type(screen.getByLabelText('Email'), 'ada@example.com')
                  await user.click(screen.getByRole('button', { name: 'Subscribe' }))
                  expect(screen.getByRole('status')).toHaveTextContent('Thanks for subscribing!')
                  expect(screen.queryByRole('button')).not.toBeInTheDocument()
                })
                ''',
                "tsx",
            ),
            section(
                "Mock the network with MSW, and add end-to-end tests",
                "Mock Service Worker intercepts requests at the network level, so your components keep calling the real `fetch` while tests (and local development) get predictable responses. Define default handlers once and override one in a test to cover errors. Finally, a handful of Playwright tests click through the critical flows, such as sign-in and checkout, in a real browser against a running app.",
                r'''
                // src/test/server.ts
                import { http, HttpResponse } from 'msw'
                import { setupServer } from 'msw/node'

                export const server = setupServer(
                  http.get('/api/products', () => HttpResponse.json([{ id: 'kb-1', name: 'Keyboard', priceCents: 8999 }])),
                )
                // In setup.ts: beforeAll(() => server.listen({ onUnhandledFrame: 'error' }))   // MSW 2: onUnhandledRequest
                //              afterEach(() => server.resetHandlers());  afterAll(() => server.close())
                // In one test:  server.use(http.get('/api/products', () => new HttpResponse(null, { status: 500 })))

                // e2e/checkout.spec.ts (Playwright: npm init playwright@latest)
                // import { expect, test } from '@playwright/test'
                // test('buy a keyboard', async ({ page }) => {
                //   await page.goto('/products/kb-1')
                //   await page.getByRole('button', { name: 'Add to cart' }).click()
                //   await page.getByRole('link', { name: /cart/i }).click()
                //   await expect(page.getByText('$89.99')).toBeVisible()
                // })
                ''',
                "typescript",
            ),
        ],
        [
            "Test behaviour through the UI, not implementation details such as state or internal functions.",
            "Prefer `getByRole` and `getByLabelText`; they also check that the UI is accessible.",
            "Use `userEvent` for interactions, `findBy` for things that appear later, and `queryBy` for absence.",
            "Mock the network at its boundary with MSW, and cover error states.",
            "Keep a few end-to-end tests for the critical flows.",
        ],
        r'''
        // ProductList.tsx
        import { useEffect, useState } from 'react'

        interface Product { id: string; name: string; priceCents: number }

        export function ProductList() {
          const [products, setProducts] = useState<Product[] | null>(null)
          const [error, setError] = useState('')
          useEffect(() => {
            fetch('http://localhost/api/products')
              .then((r) => (r.ok ? r.json() : Promise.reject(new Error(`HTTP ${r.status}`))))
              .then(setProducts)
              .catch(() => setError('Products are unavailable. Please try again.'))
          }, [])
          if (error) return <p role="alert">{error}</p>
          if (!products) return <p>Loading…</p>
          return <ul>{products.map((p) => <li key={p.id}>{p.name}: ${(p.priceCents / 100).toFixed(2)}</li>)}</ul>
        }

        // ProductList.test.tsx
        import { render, screen } from '@testing-library/react'
        import { http, HttpResponse } from 'msw'
        import { setupServer } from 'msw/node'
        import { afterAll, afterEach, beforeAll, expect, it } from 'vitest'
        import { ProductList } from './ProductList'

        const server = setupServer(
          http.get('http://localhost/api/products', () =>
            HttpResponse.json([{ id: 'kb-1', name: 'Keyboard', priceCents: 8999 }])),
        )
        beforeAll(() => server.listen({ onUnhandledFrame: 'error' }))      // fail on requests without a handler
        afterEach(() => server.resetHandlers())
        afterAll(() => server.close())

        it('shows products from the API', async () => {
          render(<ProductList />)
          expect(screen.getByText('Loading…')).toBeInTheDocument()
          expect(await screen.findByText('Keyboard: $89.99')).toBeInTheDocument()
        })

        it('shows an error when the API fails', async () => {
          server.use(http.get('http://localhost/api/products', () => new HttpResponse(null, { status: 500 })))
          render(<ProductList />)
          expect(await screen.findByRole('alert')).toHaveTextContent('Products are unavailable')
        })
        ''',
        [
            question("Which query should you usually prefer in Testing Library?",
                     ["`getByTestId`", "`getByRole` with the accessible name", "`container.querySelector`", "`getByClassName`"], 1,
                     "Role queries find elements the way users and assistive technology do, and fail when the UI isn't accessible."),
            question("You need to check that an error message is *not* shown. Which query fits?",
                     ["`getByText`", "`queryByText`, then expect it to be null", "`findByText`", "`getAllByText`"], 1,
                     "`getBy` throws when nothing matches; `queryBy` returns null, which you can assert on."),
            question("What does MSW mock?",
                     ["React components", "Network requests, at the request level, so components call the real fetch", "The DOM", "CSS"], 1,
                     "Mocking at the network boundary keeps tests close to how the app really works."),
        ],
        "tsx",
    ),
    "react-production": lesson(
        "Before real users arrive, make sure everyone can use the app, that it doesn't expose users to attacks, and that it loads fast from a CDN. Most of this comes down to habits and configuration rather than clever code.",
        [
            section(
                "Accessibility",
                "Use real elements: `<button>` for actions and `<a href>` for navigation, so that keyboard and screen-reader support come for free. Every input needs a `<label>`, icon-only buttons need an accessible name, focus must stay visible, and colour contrast must be sufficient. Announce dynamic changes (such as 'added to cart') with an `aria-live` region. Check with the keyboard alone, with a screen reader, and with automated tools such as axe.",
                r'''
                // Inaccessible: a div pretending to be a button, and an input without a label
                //   <div onClick={addToCart}>🛒</div>
                //   <input placeholder="Email" />

                export function AddToCart({ name, onAdd, added }: { name: string; onAdd: () => void; added: boolean }) {
                  return (
                    <>
                      <button type="button" onClick={onAdd} aria-label={`Add ${name} to cart`}>🛒</button>
                      <p aria-live="polite">{added ? `${name} added to your cart` : ''}</p>
                    </>
                  )
                }

                export function EmailField() {
                  return (
                    <>
                      <label htmlFor="email">Email</label>
                      <input id="email" type="email" autoComplete="email" />
                    </>
                  )
                }
                ''',
                "tsx",
            ),
            section(
                "Security in the browser",
                "React escapes text by default, so the main XSS risks are `dangerouslySetInnerHTML` (sanitise with DOMPurify first) and links built from user input (block `javascript:` URLs). Everything in the bundle is public: Vite only exposes variables prefixed `VITE_`, and they must never hold secrets. Keep sessions in `HttpOnly` cookies, add a Content-Security-Policy header, and audit dependencies (`npm audit`) regularly.",
                r'''
                import DOMPurify from 'dompurify'

                // Anything in the bundle is public: VITE_ variables are fine for URLs, never for secret keys.
                export const apiUrl: string = import.meta.env.VITE_API_URL ?? '/api'

                export function ProductDescription({ html }: { html: string }) {
                  // Only if you must render HTML (for example from a CMS): sanitise it first.
                  return <div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(html) }} />
                }

                export function SafeLink({ href, children }: { href: string; children: string }) {
                  const safe = /^https?:\/\//i.test(href) ? href : '#'      // blocks javascript: URLs from user input
                  return <a href={safe} rel="noopener noreferrer" target="_blank">{children}</a>
                }
                ''',
                "tsx",
            ),
            section(
                "Build and deploy",
                "`npm run build` type-checks and bundles the app into `dist/` with content-hashed file names, which can be served by any static host or CDN (Netlify, Vercel, Cloudflare Pages, S3 with CloudFront) or by your backend, as this course's own app does with FastAPI. Cache hashed assets for a year, never cache `index.html`, and serve `index.html` for unknown paths so that client-side routes work on reload. Add error monitoring (such as Sentry) and watch Core Web Vitals.",
                r'''
                npm run build                 # type-check, then bundle to dist/ with hashed file names
                npx vite preview              # serve the production build locally to check it

                # Caching rules for a static host or CDN:
                #   /assets/*     Cache-Control: public, max-age=31536000, immutable   (names change on every build)
                #   /index.html   Cache-Control: no-cache                               (always fetch the latest)
                # Single-page apps also need a fallback: serve index.html for unknown paths,
                # so that a reload on /products/42 doesn't return a 404.
                ''',
                "shell",
            ),
        ],
        [
            "Use semantic elements and labels; test with a keyboard, a screen reader and axe.",
            "Announce dynamic updates with `aria-live` regions.",
            "Sanitise any HTML you render, and block `javascript:` URLs from user input.",
            "Never put secrets in frontend code or `VITE_` variables; keep sessions in HttpOnly cookies.",
            "Cache hashed assets for a year, never cache `index.html`, and add an SPA fallback.",
        ],
        r'''
        // ProductCard.tsx
        import DOMPurify from 'dompurify'
        import { useState } from 'react'

        export function safeUrl(href: string): string {
          return /^https?:\/\//i.test(href) ? href : '#'
        }

        export function ProductCard({ name, descriptionHtml, reviewUrl }: { name: string; descriptionHtml: string; reviewUrl: string }) {
          const [added, setAdded] = useState(false)
          return (
            <article aria-labelledby="product-name">
              <h2 id="product-name">{name}</h2>
              <div dangerouslySetInnerHTML={{ __html: DOMPurify.sanitize(descriptionHtml) }} />
              <a href={safeUrl(reviewUrl)} rel="noopener noreferrer" target="_blank">Read reviews</a>
              <button type="button" aria-label={`Add ${name} to cart`} onClick={() => setAdded(true)}>🛒</button>
              <p aria-live="polite">{added ? `${name} added to your cart` : ''}</p>
            </article>
          )
        }

        // ProductCard.test.tsx
        import { render, screen } from '@testing-library/react'
        import userEvent from '@testing-library/user-event'
        import { expect, it } from 'vitest'
        import { ProductCard, safeUrl } from './ProductCard'

        it('is usable by name and announces updates', async () => {
          render(<ProductCard name="Keyboard" descriptionHtml="<p>Clicky</p>" reviewUrl="https://example.com/r" />)
          expect(screen.getByRole('article', { name: 'Keyboard' })).toBeInTheDocument()
          await userEvent.setup().click(screen.getByRole('button', { name: 'Add Keyboard to cart' }))
          expect(screen.getByText('Keyboard added to your cart')).toBeInTheDocument()
        })

        it('removes scripts and javascript: links from untrusted content', () => {
          const { container } = render(
            <ProductCard name="Mouse" descriptionHtml={'<img src=x onerror="alert(1)"><script>alert(2)</script><b>ok</b>'}
                         reviewUrl="javascript:alert(3)" />,
          )
          expect(container.querySelector('script')).toBeNull()
          expect(container.querySelector('img')?.getAttribute('onerror')).toBeFalsy()
          expect(screen.getByText('ok')).toBeInTheDocument()
          expect(screen.getByRole('link', { name: 'Read reviews' })).toHaveAttribute('href', '#')
          expect(safeUrl('https://shop.example.com')).toBe('https://shop.example.com')
        })
        ''',
        [
            question("Why use `<button>` instead of `<div onClick>` for actions?",
                     ["Buttons are faster", "Buttons are focusable and work with the keyboard and screen readers without extra code", "Divs can't have click handlers", "React requires it"], 1,
                     "A div needs a role, a tabIndex and key handlers to approach what a button does by default."),
            question("Can you safely put a Stripe *secret* key in `VITE_STRIPE_SECRET`?",
                     ["Yes, VITE_ variables are encrypted", "No: VITE_ variables are embedded in the public JavaScript bundle", "Only in production builds", "Only with HTTPS"], 1,
                     "Anything in the frontend bundle can be read by anyone; secret keys stay on the server."),
            question("Which caching policy suits `index.html` in a Vite build?",
                     ["Cache for a year", "`no-cache`, so browsers always check for the latest version", "Never serve it", "Cache for a week"], 1,
                     "index.html points to the hashed assets; if it were cached, users would keep loading old builds."),
        ],
        "tsx",
    ),
}
