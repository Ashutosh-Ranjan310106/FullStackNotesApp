import { CheckCircle, Cloud, Lock, NotebookPen } from 'lucide-react'
import { Button } from '../components/ui/button'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { useEffect } from 'react'
import { toast, ToastContainer } from 'react-toastify';
import "react-toastify/dist/ReactToastify.css";
import { useTheme } from '../contexts/ThemeContext';

function DefaultHomePage() {
  const { theme } = useTheme()
  const location = useLocation()
  const navigate = useNavigate()
  useEffect(() => {
    if (location.state?.showUserDeletedToast) {
      toast.success('Your account has been deleted successfully!', {
        autoClose: 4000,
        theme: theme === "light" ? "light" : "dark"
      })
      navigate('/', { replace: true, state: {} })
    }
  }, [location.state, navigate])
  return (
    <main className="flex-grow">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 sm:py-20">
        <div className="text-center">
          <NotebookPen className="h-16 w-16 text-blue-600 dark:text-blue-400 mx-auto mb-6" />
          <h1 className="text-4xl sm:text-5xl font-extrabold text-gray-900 dark:text-white mb-4">
            Welcome to NoteApp
          </h1>
          <p className="text-xl text-gray-600 dark:text-gray-300 mb-8 max-w-2xl mx-auto">
            Your personal space for capturing ideas, organizing thoughts, and boosting productivity.
          </p>
          <div className="flex justify-center mb-12">
            <Link to='/signup'>
              <Button size="lg" className="text-lg justify-start bg-blue-600 dark:bg-blue-500 dark:hover:bg-blue-600 text-white hover:bg-blue-700 transition-all">
                Get Started
              </Button>
            </Link>
          </div>
        </div>
      </div>
      <ToastContainer />
    </main>
  )
}

export default DefaultHomePage