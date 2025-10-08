import Login from './pages/Login'
import Register from './pages/Register'
import AdminDashboard from './pages/AdminDashboard'
import CustomerDashboard from './pages/CustomerDashboard'
import Suppliers from './pages/Suppliers'
import Textiles from './pages/Textiles'
import Orders from './pages/Orders'
import Sales from './pages/Sales'
import Payments from './pages/Payments'
import MyOrders from './pages/MyOrders'
import Checkout from './pages/Checkout'
import Customers from './pages/Customers'
import ForgotPassword from './pages/ForgotPassword'
import ResetPassword from './pages/ResetPassword'
import Profile from './pages/Profile'
import Cart from './pages/Cart'
import Favorites from './pages/Favorites'

const routes = {
  public: [
    { path: '/login', element: Login },
    { path: '/register', element: Register },
    { path: '/forgot-password', element: ForgotPassword },
    { path: '/reset-password', element: ResetPassword },
  ],
  customer: {
    Home: CustomerDashboard,
  },
  customerRoutes: [
    { path: '/profile', element: Profile },
    { path: '/favorites', element: Favorites },
    { path: '/cart', element: Cart },
    { path: '/my-orders', element: MyOrders },
    { path: '/checkout/:id', element: Checkout },
  ],
  adminRoutes: [
    { path: '/admin', element: AdminDashboard },
    { path: '/admin/customers', element: Customers },
    { path: '/admin/suppliers', element: Suppliers },
    { path: '/admin/textiles', element: Textiles },
    { path: '/admin/orders', element: Orders },
    { path: '/admin/sales', element: Sales },
    { path: '/admin/payments', element: Payments },
  ],
}

export default routes
