import { Typography, Box, Container, AppBar, Toolbar, Button } from '@mui/material';
import { useNavigate } from 'react-router-dom';

export default function DashboardPage() {
  const navigate = useNavigate();

  return (
    <Box>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" sx={{ flexGrow: 1 }}>
            Council Admin Portal
          </Typography>
        </Toolbar>
      </AppBar>
      <Container sx={{ mt: 4 }}>
        <Typography variant="h4" gutterBottom>
          Dashboard
        </Typography>
        <Typography paragraph>
          Welcome to the council admin portal. Create and manage votes for your local area.
        </Typography>
        <Button variant="contained" onClick={() => navigate('/create')}>
          Create New Vote
        </Button>
      </Container>
    </Box>
  );
}
