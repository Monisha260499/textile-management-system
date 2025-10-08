import React, { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useCart } from '../context/CartContext'
import { useFavorites } from '../context/FavoritesContext'

const Navbar = () => {
  const { user, logout } = useAuth()
  const { totalCount } = useCart() || { totalCount: 0 }
  const { count: favCount } = useFavorites() || { count: 0 }
  const navigate = useNavigate()
  const [open, setOpen] = useState(false)

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const linkClasses = ({ isActive }) =>
    `inline-flex items-center px-2 py-1 rounded-md transition ${isActive ? 'text-white font-semibold' : 'text-white/90 hover:text-white'}`

  return (
    <header className="sticky top-0 z-20">
      <div className="w-full px-0">
        <div className="mt-0 mb-0 rounded-none bg-gradient-to-r from-orange-300 via-pink-400 to-purple-700 text-white">
          <div className="h-14 md:h-16 lg:h-20 px-4 md:px-6 flex items-center gap-4">
            {/* Brand */}
            <Link
              to={user?.role === 'admin' ? '/admin' : '/'}
              className="flex items-center gap-2 text-white"
              aria-label="Home"
              title="Home"
            >
              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" className="h-6 w-6 md:h-7 md:w-7 lg:h-8 lg:w-8">
                <path d="M3 3h2l.6 3m0 0L7 14h10l2-9H5.6Z"/>
                <circle cx="9" cy="18" r="1.8"/>
                <circle cx="17" cy="18" r="1.8"/>
              </svg>
              <span className="hidden sm:inline font-semibold tracking-wide text-base md:text-lg lg:text-xl">Shoppling</span>
            </Link>

            {/* Desktop Nav */}
            <nav className="ml-6 hidden md:flex items-center gap-3">
              {user ? (
                user.role === 'admin' ? (
                  <>
                    <NavLink to="/admin" className={linkClasses}>Dashboard</NavLink>
                    <NavLink to="/admin/customers" className={linkClasses}>Customers</NavLink>
                    <NavLink to="/admin/suppliers" className={linkClasses}>Suppliers</NavLink>
                    <NavLink to="/admin/textiles" className={linkClasses}>Textiles</NavLink>
                    <NavLink to="/admin/orders" className={linkClasses}>Orders</NavLink>
                    <NavLink to="/admin/sales" className={linkClasses}>Sales</NavLink>
                    <NavLink to="/admin/payments" className={linkClasses}>Payments</NavLink>
                  </>
                ) : (
                  <>
                    <NavLink to="/" className={linkClasses}>Home</NavLink>
                    <NavLink to="/profile" className={linkClasses}>Profile</NavLink>
                    <NavLink to="/my-orders" className={linkClasses}>My Orders</NavLink>
                  </>
                )
              ) : null}
            </nav>

            <div className="ml-auto flex items-center gap-3">
              {/* Welcome message (desktop) */}
              {user && (
                <div className="hidden md:block text-white/90 mr-1">
                  {`Welcome, ${(((user?.first_name || '') + ' ' + (user?.last_name || '')).trim()) || user?.username || ''}`}
                </div>
              )}
              {/* Favorites */}
              {user && user.role === 'customer' && (
                <Link to="/favorites" className="relative text-white/90 hover:text-white" aria-label="Favorites">
                  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="currentColor" className="h-5 w-5 md:h-6 md:w-6 lg:h-7 lg:w-7">
                    <path d="M11.645 20.91l-.007-.003-.022-.012a15.247 15.247 0 01-.383-.218 25.18 25.18 0 01-4.244-3.17C4.688 15.36 3 13.272 3 10.75 3 8.708 4.708 7 6.75 7c1.3 0 2.408.574 3.2 1.482.163.188.312.386.45.593a6.02 6.02 0 01.45-.593C11.641 7.574 12.75 7 14.05 7 16.092 7 17.8 8.708 17.8 10.75c0 2.522-1.688 4.61-3.989 6.756a25.175 25.175 0 01-4.244 3.17 15.247 15.247 0 01-.383.218l-.022.012-.007.003z" />
                  </svg>
                  <span className="absolute -top-1 -right-1 text-[10px] bg-white text-rose-600 rounded-full px-1.5 py-0.5">{favCount || 0}</span>
                </Link>
              )}

              {/* Cart */}
              {user && user.role === 'customer' && (
                <Link to="/cart" className="relative text-white/90 hover:text-white" aria-label="Cart">
                  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" className="h-5 w-5 md:h-6 md:w-6 lg:h-7 lg:w-7">
                    <path d="M3 3h2l.6 3m0 0L7 14h10l2-9H5.6Z"/>
                    <circle cx="9" cy="18" r="1.6"/>
                    <circle cx="17" cy="18" r="1.6"/>
                  </svg>
                  <span className="absolute -top-1 -right-1 text-[10px] bg-white text-rose-600 rounded-full px-1.5 py-0.5">{totalCount || 0}</span>
                </Link>
              )}

              {user ? (
                <>
                  <button onClick={handleLogout} className="hidden md:inline-flex px-3 py-1.5 lg:px-4 lg:py-2 bg-white text-rose-600 rounded-md hover:bg-gray-100">Logout</button>
                </>
              ) : (
                <div className="hidden md:flex items-center gap-3">
                  <NavLink to="/login" className={linkClasses}>Login</NavLink>
                  <NavLink to="/register" className="inline-flex items-center px-3 py-1.5 rounded-md bg-white text-rose-600 hover:bg-gray-100">Register</NavLink>
                </div>
              )}

              {/* Mobile menu button */}
              <button className="md:hidden p-2 rounded hover:bg-gray-100" onClick={() => setOpen(!open)} aria-label="Toggle Menu">
                <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="h-6 w-6">
                  <path d="M4 6h16M4 12h16M4 18h16" />
                </svg>
              </button>
            </div>
          </div>

          {/* Mobile dropdown */}
          {open && (
            <div className="md:hidden border-t border-gray-100 px-4 pb-3">
              <div className="py-3 flex flex-col gap-2">
                {user && (
                  <div className="text-gray-700 font-medium mb-1">
                    {`Welcome, ${(((user?.first_name || '') + ' ' + (user?.last_name || '')).trim()) || user?.username || ''}`}
                  </div>
                )}
                {user ? (
                  user.role === 'admin' ? (
                    <>
                      <NavLink onClick={() => setOpen(false)} to="/admin" className={linkClasses}>Dashboard</NavLink>
                      <NavLink onClick={() => setOpen(false)} to="/admin/customers" className={linkClasses}>Customers</NavLink>
                      <NavLink onClick={() => setOpen(false)} to="/admin/suppliers" className={linkClasses}>Suppliers</NavLink>
                      <NavLink onClick={() => setOpen(false)} to="/admin/textiles" className={linkClasses}>Textiles</NavLink>
                      <NavLink onClick={() => setOpen(false)} to="/admin/orders" className={linkClasses}>Orders</NavLink>
                      <NavLink onClick={() => setOpen(false)} to="/admin/sales" className={linkClasses}>Sales</NavLink>
                      <NavLink onClick={() => setOpen(false)} to="/admin/payments" className={linkClasses}>Payments</NavLink>
                    </>
                  ) : (
                    <>
                      <NavLink onClick={() => setOpen(false)} to="/" className={linkClasses}>Home</NavLink>
                      <NavLink onClick={() => setOpen(false)} to="/profile" className={linkClasses}>Profile</NavLink>
                      <NavLink onClick={() => setOpen(false)} to="/my-orders" className={linkClasses}>My Orders</NavLink>
                    </>
                  )
                ) : (
                  <>
                    <NavLink onClick={() => setOpen(false)} to="/login" className={linkClasses}>Login</NavLink>
                    <NavLink onClick={() => setOpen(false)} to="/register" className={linkClasses}>Register</NavLink>
                  </>
                )}

                {user && (
                  <button onClick={() => { setOpen(false); handleLogout() }} className="mt-1 inline-flex px-3 py-1.5 bg-indigo-600 text-white rounded-md">Logout</button>
                )}
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  )
}

export default Navbar
