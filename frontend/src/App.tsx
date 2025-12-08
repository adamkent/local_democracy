import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import HomePage from './pages/HomePage';
import VoteCardsPage from './pages/VoteCardsPage';
import VoteCardDetailPage from './pages/VoteCardDetailPage';
import VoteDetailPage from './pages/VoteDetailPage';
import AuthSuccessPage from './pages/AuthSuccessPage';
import Layout from './components/Layout';

// GOV.UK inspired theme
const theme = createTheme({
  palette: {
    primary: {
      main: '#1d70b8', // GOV.UK blue
    },
    secondary: {
      main: '#00703c', // GOV.UK green
    },
    background: {
      default: '#f3f2f1',
      paper: '#ffffff',
    },
    text: {
      primary: '#0b0c0c', // GOV.UK black
    },
  },
  typography: {
    fontFamily: '"GDS Transport", arial, sans-serif',
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Layout>
          <Routes>
            <Route path="/" element={<HomePage />} />
            <Route path="/dashboard" element={<VoteCardsPage />} />
            <Route path="/vote-cards" element={<VoteCardsPage />} />
            <Route path="/vote-cards/:id" element={<VoteDetailPage />} />
            <Route path="/auth/success" element={<AuthSuccessPage />} />
          </Routes>
        </Layout>
      </Router>
    </ThemeProvider>
  );
}

export default App;
