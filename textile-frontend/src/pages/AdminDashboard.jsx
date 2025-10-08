import React, { useEffect, useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api'

const StatCard = ({ title, value, accent = 'indigo', onClick }) => {
  const clickable = typeof onClick === 'function'
  return (
    <div
      className={`bg-white rounded-xl shadow p-4 border border-gray-100 ${clickable ? 'cursor-pointer hover:shadow-md transition' : ''}`}
      onClick={onClick}
      role={clickable ? 'button' : undefined}
      tabIndex={clickable ? 0 : undefined}
    >
      <div className="text-xs text-gray-500">{title}</div>
      <div className={`mt-1 text-2xl font-semibold text-${accent}-700`}>{value}</div>
    </div>
  )
}

const BarChart = ({ data, height = 180 }) => {
  const max = Math.max(1, ...data.map(d => d.value))
  const barW = 40
  const gap = 20
  const width = data.length * barW + (data.length - 1) * gap
  return (
    <svg width={width} height={height} className="overflow-visible">
      {data.map((d, i) => {
        const h = Math.round((d.value / max) * (height - 30))
        const x = i * (barW + gap)
        const y = height - h
        return (
          <g key={i}>
            <rect x={x} y={y} width={barW} height={h} rx={6} className="fill-indigo-500" />
            <text x={x + barW / 2} y={height} textAnchor="middle" className="fill-gray-500 text-xs">{d.label}</text>
          </g>
        )
      })}
    </svg>
  )
}

const PieChart = ({ dataMap, size = 180 }) => {
  const entries = Object.entries(dataMap)
  const total = Math.max(1, entries.reduce((a, [, v]) => a + v, 0))
  const colors = ['#6366f1', '#22c55e', '#f59e0b', '#ef4444']
  let angle = 0
  const r = size / 2
  const cx = r, cy = r
  const slices = entries.map(([k, v], i) => {
    const a0 = angle
    const a1 = angle + (v / total) * Math.PI * 2
    angle = a1
    const x0 = cx + r * Math.cos(a0)
    const y0 = cy + r * Math.sin(a0)
    const x1 = cx + r * Math.cos(a1)
    const y1 = cy + r * Math.sin(a1)
    const large = a1 - a0 > Math.PI ? 1 : 0
    const d = `M ${cx} ${cy} L ${x0} ${y0} A ${r} ${r} 0 ${large} 1 ${x1} ${y1} Z`
    return <path key={k} d={d} fill={colors[i % colors.length]} />
  })
  return (
    <div className="flex items-center gap-4">
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>{slices}</svg>
      <div className="space-y-2">
        {entries.map(([k, v], i) => (
          <div key={k} className="flex items-center gap-2 text-sm text-gray-600">
            <span className="inline-block w-3 h-3 rounded" style={{ background: ['#6366f1','#22c55e','#f59e0b','#ef4444'][i % 4] }} />
            <span className="capitalize">{k}</span>
            <span className="text-gray-400">•</span>
            <span>{v}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

const AdminDashboard = () => {
  const [stats, setStats] = useState(null)
  const navigate = useNavigate()
  const [sales, setSales] = useState([])

  useEffect(() => {
    const load = async () => {
      const [s, sl] = await Promise.all([
        api.get('dashboard/admin/'),
        api.get('sales/'),
      ])
      setStats(s.data)
      setSales(sl.data.results ?? sl.data)
    }
    load()
  }, [])

  const { monthlyRevenue, statusCounts } = useMemo(() => {
    // Dummy revenue breakdown for Apr–Aug (in order):
    const monthlyRevenue = [
      { label: 'Apr', value: 12000 },
      { label: 'May', value: 15000 },
      { label: 'Jun', value: 18000 },
      { label: 'Jul', value: 22000 },
      { label: 'Aug', value: 26000 },
    ]

    // Keep status distribution based on actual sales
    const statusCounts = { ordered: 0, shipped: 0, delivered: 0, cancelled: 0 }
    for (const s of sales) {
      if (statusCounts[s.status] !== undefined) statusCounts[s.status] += 1
    }

    return { monthlyRevenue, statusCounts }
  }, [sales])

  if (!stats) return <div className="p-6">Loading...</div>

  return (
    <div className="min-h-screen w-full relative">
      {/* Background gradient to match login/register */}
      <div className="absolute inset-0 bg-gradient-to-br from-orange-300 via-pink-400 to-purple-700" />
      <div className="absolute inset-0 bg-gradient-to-tr from-black/10 via-white/10 to-black/10 mix-blend-overlay" />
      <div className="absolute inset-0 backdrop-blur-[2px]" />

      <div className="relative z-10 max-w-7xl mx-auto p-4">
        <h1 className="text-2xl font-semibold mb-4">Admin Dashboard</h1>

      {/* Stat cards */}
        <div className="grid grid-cols-2 md:grid-cols-6 gap-4 mb-6">
          <StatCard title="Suppliers" value={stats.total_suppliers} accent="indigo" onClick={() => navigate('/admin/suppliers')} />
          <StatCard title="Textiles" value={stats.total_textiles} accent="violet" onClick={() => navigate('/admin/textiles')} />
          <StatCard title="Orders" value={stats.total_orders} accent="amber" onClick={() => navigate('/admin/orders')} />
          <StatCard title="Sales" value={stats.total_sales} accent="emerald" onClick={() => navigate('/admin/sales')} />
          <StatCard title="Revenue" value={`₹${stats.total_revenue ?? 0}`} accent="rose" />
          <StatCard title="Low Stock" value={stats.low_stock_textiles} accent="fuchsia" onClick={() => navigate('/admin/textiles?stock=low')} />
        </div>

      {/* Charts row */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 mb-8">
          <div className="lg:col-span-2 bg-white rounded-xl shadow p-4 border border-gray-100">
            <div className="flex items-center justify-between mb-3">
              <div className="font-medium">Revenue Breakdown (last 6 months)</div>
            </div>
            <div className="overflow-x-auto">
              <BarChart data={monthlyRevenue} />
            </div>
          </div>
          <div className="bg-white rounded-xl shadow p-4 border border-gray-100">
            <div className="font-medium mb-3">Segments (Order Status)</div>
            <PieChart dataMap={statusCounts} />
          </div>
        </div>
      </div>
    </div>
  )
}

export default AdminDashboard
