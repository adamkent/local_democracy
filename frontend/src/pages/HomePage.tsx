import { Typography, Box, Button, Paper } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import HowToVoteIcon from '@mui/icons-material/HowToVote';

export default function HomePage() {
  const navigate = useNavigate();

  const handleGetStarted = () => {
    const authEndpoint = `${import.meta.env.VITE_API_URL}/auth/mock-login`;
    console.log('[HomePage] Redirecting to auth endpoint:', authEndpoint);
    window.location.href = authEndpoint;
  };

  return (
    <Box>
      <Paper
        elevation={0}
        sx={{
          p: 6,
          mb: 4,
          backgroundColor: '#1d70b8',
          color: 'white',
          textAlign: 'center',
        }}
      >
        <HowToVoteIcon sx={{ fontSize: 60, mb: 2 }} />
        <Typography variant="h3" component="h1" gutterBottom>
          Have Your Say on Local Matters
        </Typography>
        <Typography variant="h6" sx={{ mb: 4, opacity: 0.9 }}>
          Vote on council decisions that affect your community
        </Typography>
        <Button
          variant="contained"
          size="large"
          onClick={handleGetStarted}
          sx={{
            backgroundColor: 'white',
            color: '#1d70b8',
            '&:hover': {
              backgroundColor: '#f3f2f1',
            },
          }}
        >
          Sign in with GOV.UK
        </Button>
      </Paper>

      <Box sx={{ maxWidth: 800, mx: 'auto' }}>
        <Typography variant="h4" component="h2" gutterBottom>
          What is Local Democracy?
        </Typography>
        <Typography paragraph>
          Local Democracy is a platform that enables you to vote directly on matters affecting your local council area.
          Instead of only elected councillors making decisions, you can now have your say on:
        </Typography>
        <Box component="ul" sx={{ mb: 3 }}>
          <li>
            <Typography>Council spending plans and budgets</Typography>
          </li>
          <li>
            <Typography>Planning applications and developments</Typography>
          </li>
          <li>
            <Typography>Local services and facilities</Typography>
          </li>
          <li>
            <Typography>Community consultations</Typography>
          </li>
        </Box>

        <Typography variant="h5" component="h3" gutterBottom sx={{ mt: 4 }}>
          How it works
        </Typography>
        <Box component="ol" sx={{ mb: 3 }}>
          <li>
            <Typography paragraph>
              <strong>Sign in securely</strong> using your GOV.UK Digital ID
            </Typography>
          </li>
          <li>
            <Typography paragraph>
              <strong>Verify your address</strong> to access your local council's votes
            </Typography>
          </li>
          <li>
            <Typography paragraph>
              <strong>View active votes</strong> on matters in your area
            </Typography>
          </li>
          <li>
            <Typography paragraph>
              <strong>Cast your vote</strong> on issues that matter to you
            </Typography>
          </li>
        </Box>

        <Paper sx={{ p: 3, backgroundColor: '#f3f2f1', mt: 4 }}>
          <Typography variant="h6" gutterBottom>
            Secure and Verified
          </Typography>
          <Typography>
            Your identity is verified using GOV.UK's Digital ID system, ensuring one vote per person.
            Your address is matched against the electoral register to ensure you only vote on matters in your council area.
          </Typography>
        </Paper>
      </Box>
    </Box>
  );
}
