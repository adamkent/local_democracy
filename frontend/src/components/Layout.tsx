import { ReactNode } from 'react';
import { Box, Container, AppBar, Toolbar, Typography, Button } from '@mui/material';
import { Link as RouterLink } from 'react-router-dom';
import HowToVoteIcon from '@mui/icons-material/HowToVote';

interface LayoutProps {
  children: ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  const handleLogin = () => {
    const authEndpoint = `${import.meta.env.VITE_API_URL}/auth/mock-login`;
    console.log('[Layout] Redirecting to auth endpoint:', authEndpoint);
    window.location.href = authEndpoint;
  };

  return (
    <Box sx={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <AppBar position="static" sx={{ backgroundColor: '#0b0c0c' }}>
        <Toolbar>
          <HowToVoteIcon sx={{ mr: 2 }} />
          <Typography
            variant="h6"
            component={RouterLink}
            to="/"
            sx={{
              flexGrow: 1,
              textDecoration: 'none',
              color: 'inherit',
            }}
          >
            Local Democracy
          </Typography>
          <Button color="inherit" onClick={handleLogin}>
            Sign in with GOV.UK
          </Button>
        </Toolbar>
      </AppBar>

      <Container component="main" sx={{ mt: 4, mb: 4, flex: 1 }}>
        {children}
      </Container>

      <Box
        component="footer"
        sx={{
          py: 3,
          px: 2,
          mt: 'auto',
          backgroundColor: '#f3f2f1',
          borderTop: '1px solid #b1b4b6',
        }}
      >
        <Container maxWidth="lg">
          <Typography variant="body2" color="text.secondary" align="center">
            © {new Date().getFullYear()} Local Democracy Platform
          </Typography>
          <Typography variant="body2" color="text.secondary" align="center">
            Powered by GOV.UK Digital Identity
          </Typography>
        </Container>
      </Box>
    </Box>
  );
}
