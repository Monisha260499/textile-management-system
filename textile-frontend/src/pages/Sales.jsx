import React, { useEffect, useMemo, useState } from 'react'
import api from '../api'
import { useAuth } from '../context/AuthContext'

const Sales = () => {
  const { user } = useAuth()
  const [sales, setSales] = useState([])
  const [loading, setLoading] = useState(true)
  const [viewMode, setViewMode] = useState('list')
  const [query, setQuery] = useState('')
  const load = async () => {
    setLoading(true)
    const { data } = await api.get('sales/')
    setSales(data.results ?? data)
    setLoading(false)
  }
  useEffect(() => { load() }, [])
  const updateStatus = async (id, status) => {
    await api.patch(`sales/${id}/`, { status })
    load()
  }
  const filtered = useMemo(() => {
    const q = query.toLowerCase().trim()
    const base = q
      ? sales.filter(s => (
          String(s.id).includes(q) ||
          s.textile_name?.toLowerCase().includes(q) ||
          s.user_name?.toLowerCase().includes(q) ||
          s.status?.toLowerCase().includes(q)
        ))
      : sales
    // Always sort ascending by id
    return [...base].sort((a, b) => (a?.id ?? 0) - (b?.id ?? 0))
  }, [sales, query])

  if (loading) return <div className="p-6">Loading...</div>

  return (
    <div className="min-h-screen w-full relative">
      <div className="absolute inset-0 bg-gradient-to-br from-orange-300 via-pink-400 to-purple-700" />
      <div className="absolute inset-0 bg-gradient-to-tr from-black/10 via-white/10 to-black/10 mix-blend-overlay" />
      <div className="absolute inset-0 backdrop-blur-[2px]" />
      <div className="relative z-10 max-w-7xl mx-auto p-4">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-3 mb-4">
          <h1 className="text-2xl font-semibold text-white/95">Sales</h1>
          <div className="flex items-center gap-2">
            <div className="relative">
              <input value={query} onChange={(e)=>setQuery(e.target.value)} placeholder="Search sales..." className="rounded-full bg-white/90 px-4 py-2 pr-8 text-sm shadow border border-white/60" />
              <span className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-400">🔍</span>
            </div>
            <button onClick={()=>setViewMode('list')} className={`px-3 py-2 text-sm rounded ${viewMode==='list'?'bg-white text-gray-800':'bg-white/30 text-white/90'}`}>List</button>
            <button onClick={()=>setViewMode('grid')} className={`px-3 py-2 text-sm rounded ${viewMode==='grid'?'bg-white text-gray-800':'bg-white/30 text-white/90'}`}>Grid</button>
          </div>
        </div>

        {viewMode === 'list' ? (
          <div className="overflow-x-auto bg-white rounded-xl shadow border border-gray-100">
            <table className="min-w-full text-sm">
              <thead>
                <tr className="bg-gray-50 text-left text-sm">
                  <th className="px-4 py-2">#</th>
                  {user?.role === 'admin' && <th className="px-4 py-2">Customer</th>}
                  <th className="px-4 py-2">Textile</th>
                  <th className="px-4 py-2">Qty</th>
                  <th className="px-4 py-2">Total</th>
                  <th className="px-4 py-2">Status</th>
                  {user?.role === 'admin' && <th className="px-4 py-2">Actions</th>}
                </tr>
              </thead>
              <tbody>
                {filtered.map(s => (
                  <tr key={s.id} className="border-t">
                    <td className="px-4 py-2">{s.id}</td>
                    {user?.role === 'admin' && <td className="px-4 py-2">{s.user_name}</td>}
                    <td className="px-4 py-2">{s.textile_name}</td>
                    <td className="px-4 py-2">{s.quantity}</td>
                    <td className="px-4 py-2">₹{s.total_price}</td>
                    <td className="px-4 py-2 capitalize">{s.status}</td>
                    {user?.role === 'admin' && (
                      <td className="px-4 py-2">
                        <div className="flex gap-2">
                          {['ordered','shipped','delivered'].map(st => (
                            <button key={st} onClick={() => updateStatus(s.id, st)} className={`px-2.5 py-1 text-xs rounded text-white ${st==='delivered'?'bg-green-600':st==='shipped'?'bg-blue-600':st==='cancelled'?'bg-red-600':'bg-gray-600'}`}>{st}</button>
                          ))}
                        </div>
                      </td>
                    )}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filtered.map(s => (
              <div key={s.id} className="bg-white rounded shadow border border-gray-100 p-4">
                <div className="font-semibold">Sale #{s.id}</div>
                {user?.role === 'admin' && <div className="text-sm text-gray-600">Customer: {s.user_name}</div>}
                <div className="text-sm text-gray-600">Textile: {s.textile_name}</div>
                <div className="text-sm text-gray-600">Qty: {s.quantity}</div>
                <div className="text-sm text-gray-600">Total: ₹{s.total_price}</div>
                <div className="text-sm text-gray-600 capitalize">Status: {s.status}</div>
                {user?.role === 'admin' && (
                  <div className="mt-3 flex gap-2">
                    {['ordered','shipped','delivered'].map(st => (
                      <button key={st} onClick={() => updateStatus(s.id, st)} className={`px-2.5 py-1 text-xs rounded text-white ${st==='delivered'?'bg-green-600':st==='shipped'?'bg-blue-600':st==='cancelled'?'bg-red-600':'bg-gray-600'}`}>{st}</button>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Sales
