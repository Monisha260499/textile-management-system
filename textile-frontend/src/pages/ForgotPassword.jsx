import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api'

const ForgotPassword = () => {
  const navigate = useNavigate()
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  const onSubmit = async (e) => {
    e.preventDefault()
    setMessage('')
    setError('')
    if (password !== confirm) { setError("Passwords don't match"); return }
    setLoading(true)
    try {
      await api.post('auth/password-reset-direct/', { username, password })
      setMessage('Password has been reset. Redirecting to login...')
      setTimeout(() => navigate('/login'), 1200)
    } catch (e) {
      const details = e?.response?.data?.detail || 'Reset failed.'
      const errs = Array.isArray(e?.response?.data?.errors) ? e.response.data.errors.join(' ') : ''
      setError(errs ? `${details} — ${errs}` : details)
    } finally { setLoading(false) }
  }

  return (
    <div className="min-h-screen w-full relative flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-gradient-to-br from-orange-300 via-pink-400 to-purple-700" />
      <div className="absolute inset-0 bg-gradient-to-tr from-black/10 via-white/10 to-black/10 mix-blend-overlay" />
      <div className="absolute inset-0 backdrop-blur-[2px]" />

      <div className="relative z-10 w-full max-w-md bg-white/90 backdrop-blur rounded-xl shadow-2xl p-6 border border-white/60">
        <h1 className="text-2xl font-semibold mb-2">Reset Password</h1>
        <p className="text-sm text-gray-600 mb-4">Enter your username and a new password.</p>
        {message && <div className="mb-3 p-2 text-sm text-green-800 bg-green-50 border border-green-200 rounded">{message}</div>}
        {error && <div className="mb-3 p-2 text-sm text-red-800 bg-red-50 border border-red-200 rounded">{error}</div>}
        <div className="text-xs text-gray-500 mb-2">Password must be at least 8 characters, not common, and not numeric only.</div>
        <form onSubmit={onSubmit} className="space-y-3">
          <div>
            <label className="block text-sm text-gray-700 mb-1">Username</label>
            <input value={username} onChange={(e)=>setUsername(e.target.value)} className="w-full border rounded px-3 py-2" required />
          </div>
          <div>
            <label className="block text-sm text-gray-700 mb-1">New Password</label>
            <input value={password} onChange={(e)=>setPassword(e.target.value)} type="password" className="w-full border rounded px-3 py-2" required />
          </div>
          <div>
            <label className="block text-sm text-gray-700 mb-1">Confirm Password</label>
            <input value={confirm} onChange={(e)=>setConfirm(e.target.value)} type="password" className="w-full border rounded px-3 py-2" required />
          </div>
          <button disabled={loading} className="w-full py-2 bg-emerald-600 text-white rounded disabled:opacity-60">
            {loading ? 'Resetting...' : 'Reset Password'}
          </button>
        </form>
      </div>
    </div>
  )
}

export default ForgotPassword
