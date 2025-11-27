import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import DashboardPage from './pages/DashboardPage';
import CreateVotePage from './pages/CreateVotePage';

const theme = createTheme({
  palette: {
    primary: {
      main: '#1d70b8',
    },
    secondary: {
      main: '#00703c',
    },
    background: {
      default: '#f3f2f1',
      paper: '#ffffff',
    },
    text: {
      primary: '#0b0c0c',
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
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/create" element={<CreateVotePage />} />
        </Routes>
      </Router>
    </ThemeProvider>
  );
}

export default App;
