import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';

const initial = { status: '', start: '', end: '' };

function OrderDesk() {
  const [draft, setDraft] = useState(initial);
  const [query, setQuery] = useState({ ...initial, page: 1 });
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [pageSize] = useState(() => new URLSearchParams(window.location.search).get('page_size') || '3');

  useEffect(() => {
    const controller = new AbortController();
    const params = new URLSearchParams({ page: String(query.page), page_size: pageSize });
    for (const key of Object.keys(initial)) {
      if (query[key]) params.set(key, query[key]);
    }
    setError('');
    setLoading(true);
    fetch('/api/orders?' + params, { signal: controller.signal })
      .then(res => {
        if (!res.ok) throw new Error('Unable to load orders. Check the filter values.');
        return res.json();
      })
      .then(data => { if (!controller.signal.aborted) setResult(data); })
      .catch(err => {
        if (!controller.signal.aborted) {
          setResult(null);
          setError(err.message);
        }
      })
      .finally(() => { if (!controller.signal.aborted) setLoading(false); });
    return () => controller.abort();
  }, [query, pageSize]);

  const update = event => {
    const { name, value } = event.target;
    setDraft(prev => ({ ...prev, [name]: value }));
  };
  const move = page => setQuery(prev => ({ ...prev, page }));
  const pages = result ? Math.max(1, Math.ceil(result.total / result.page_size)) : 1;
  return <main>
    <h1>Orders</h1>
    <form onSubmit={event => { event.preventDefault(); setQuery({ ...draft, page: 1 }); }}>
      <label htmlFor="order-status">Status</label>{' '}
      <select id="order-status" name="status" value={draft.status} onChange={update}>
        <option value="">All</option><option value="shipped">Shipped</option>
        <option value="pending">Pending</option><option value="cancelled">Cancelled</option>
      </select>{' '}
      <label>Start date <input name="start" type="date" value={draft.start} onChange={update}/></label>{' '}
      <label>End date <input name="end" type="date" value={draft.end} onChange={update}/></label>{' '}
      <button type="submit">Apply filters</button>
    </form>
    {loading && <p role="status">Loading orders…</p>}
    {error && <p role="alert">{error}</p>}
    {result && !loading && <>
      <p>Total orders: {result.total}</p>
      {result.items.length === 0 && <p>No orders found.</p>}
      <table>
        <thead><tr><th>Order ID</th><th>Created at (UTC)</th><th>Status</th><th>Total (KRW)</th></tr></thead>
        <tbody>{result.items.map(o => <tr key={o.order_id}>
          <td>{o.order_id}</td><td>{o.created_at}</td><td>{o.status}</td><td>{o.total}</td>
        </tr>)}</tbody>
      </table>
      <nav aria-label="Order pages">
        <button disabled={result.page <= 1} onClick={() => move(result.page - 1)}>Previous</button>{' '}
        <span>Page {result.page} of {pages}</span>{' '}
        <button disabled={result.page >= pages} onClick={() => move(result.page + 1)}>Next</button>
      </nav>
    </>}
  </main>;
}

createRoot(document.getElementById('root')).render(<OrderDesk/>);
