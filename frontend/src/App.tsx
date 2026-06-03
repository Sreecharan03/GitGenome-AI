import { Routes, Route } from 'react-router-dom'
import { UserProvider } from './context/UserContext'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Repositories from './pages/Repositories'
import Roles from './pages/Roles'
import Search from './pages/Search'
import Jobs from './pages/Jobs'

export default function App() {
  return (
    <UserProvider>
      <Routes>
        <Route element={<Layout />}>
          <Route index        element={<Dashboard />} />
          <Route path="repositories" element={<Repositories />} />
          <Route path="roles"        element={<Roles />} />
          <Route path="search"       element={<Search />} />
          <Route path="jobs"         element={<Jobs />} />
        </Route>
      </Routes>
    </UserProvider>
  )
}
