import { useState, useEffect } from 'react';
import {
  Typography,
  Box,
  Container,
  AppBar,
  Toolbar,
  Button,
  Card,
  CardContent,
  CardActions,
  Chip,
  Grid,
  CircularProgress,
  Alert,
} from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { format } from 'date-fns';

interface VoteCard {
  id: string;
  title: string;
  description: string;
  start_time: string;
  end_time: string;
  status: string;
  vote_count?: number;
}

export default function DashboardPage() {
  const navigate = useNavigate();
  const [voteCards, setVoteCards] = useState<VoteCard[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchVoteCards();
  }, []);

  const fetchVoteCards = async () => {
    try {
      console.log('[AdminDashboard] Fetching vote cards');
      const response = await fetch(`${import.meta.env.VITE_API_URL}/vote-cards`, {
        credentials: 'include',
      });

      if (response.ok) {
        const data = await response.json();
        console.log('[AdminDashboard] Vote cards:', data);
        setVoteCards(data);
      } else {
        console.error('[AdminDashboard] Failed to fetch, status:', response.status);
      }
    } catch (err) {
      console.error('[AdminDashboard] Error:', err);
      setError('Failed to load vote cards');
    } finally {
      setLoading(false);
    }
  };

  const handlePublish = async (voteCardId: string) => {
    try {
      console.log('[AdminDashboard] Publishing vote card:', voteCardId);
      const response = await fetch(
        `${import.meta.env.VITE_API_URL}/admin/vote-cards/${voteCardId}/publish`,
        {
          method: 'PUT',
          credentials: 'include',
        }
      );

      if (response.ok) {
        console.log('[AdminDashboard] Vote card published');
        fetchVoteCards(); // Refresh list
      } else {
        const errorData = await response.json();
        alert(`Failed to publish: ${errorData.detail}`);
      }
    } catch (err) {
      console.error('[AdminDashboard] Publish error:', err);
      alert('Failed to publish vote card');
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'draft':
        return 'default';
      case 'published':
        return 'success';
      case 'closed':
        return 'error';
      default:
        return 'default';
    }
  };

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
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 3 }}>
          <Typography variant="h4">
            Dashboard
          </Typography>
          <Button variant="contained" onClick={() => navigate('/create')}>
            Create New Vote
          </Button>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {loading ? (
          <Box sx={{ display: 'flex', justifyContent: 'center', mt: 4 }}>
            <CircularProgress />
          </Box>
        ) : voteCards.length === 0 ? (
          <Card>
            <CardContent>
              <Typography color="text.secondary">
                No vote cards yet. Create your first vote to get started.
              </Typography>
            </CardContent>
          </Card>
        ) : (
          <Grid container spacing={3}>
            {voteCards.map((card) => (
              <Grid item xs={12} md={6} key={card.id}>
                <Card>
                  <CardContent>
                    <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                      <Typography variant="h6" component="div">
                        {card.title}
                      </Typography>
                      <Chip
                        label={card.status}
                        color={getStatusColor(card.status)}
                        size="small"
                      />
                    </Box>
                    <Typography color="text.secondary" sx={{ mb: 2 }}>
                      {card.description.substring(0, 150)}
                      {card.description.length > 150 ? '...' : ''}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      Start: {format(new Date(card.start_time), 'PPp')}
                    </Typography>
                    <Typography variant="body2" color="text.secondary">
                      End: {format(new Date(card.end_time), 'PPp')}
                    </Typography>
                    {card.vote_count !== undefined && (
                      <Typography variant="body2" color="primary" sx={{ mt: 1 }}>
                        Votes: {card.vote_count}
                      </Typography>
                    )}
                  </CardContent>
                  <CardActions>
                    {card.status === 'draft' && (
                      <Button
                        size="small"
                        variant="contained"
                        onClick={() => handlePublish(card.id)}
                      >
                        Publish
                      </Button>
                    )}
                    {card.status === 'published' && (
                      <Button size="small" disabled>
                        Active
                      </Button>
                    )}
                    {card.status === 'closed' && (
                      <Button size="small" variant="outlined">
                        View Results
                      </Button>
                    )}
                  </CardActions>
                </Card>
              </Grid>
            ))}
          </Grid>
        )}
      </Container>
    </Box>
  );
}
