import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Box, Typography, CircularProgress } from '@mui/material';

export default function AuthSuccessPage() {
  const navigate = useNavigate();

  useEffect(() => {
    // Redirect to vote cards page after successful authentication
    setTimeout(() => {
      navigate('/vote-cards');
    }, 2000);
  }, [navigate]);

  return (
    <Box
      sx={{
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '60vh',
      }}
    >
      <CircularProgress size={60} sx={{ mb: 3 }} />
      <Typography variant="h5" gutterBottom>
        Authentication Successful
      </Typography>
      <Typography color="text.secondary">
        Redirecting you to the voting page...
      </Typography>
    </Box>
  );
}
