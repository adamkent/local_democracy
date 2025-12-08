import { useEffect, useState } from 'react';
import { Typography, Box, Card, CardContent, CardActions, Button, Chip, Grid } from '@mui/material';
import { useNavigate } from 'react-router-dom';
import { format } from 'date-fns';

interface VoteCard {
  id: string;
  title: string;
  description: string;
  start_time: string;
  end_time: string;
  status: string;
}

export default function VoteCardsPage() {
  const [voteCards, setVoteCards] = useState<VoteCard[]>([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchVoteCards();
  }, []);

  const fetchVoteCards = async () => {
    try {
      console.log('[VoteCardsPage] Fetching vote cards from:', `${import.meta.env.VITE_API_URL}/vote-cards`);
      const response = await fetch(`${import.meta.env.VITE_API_URL}/vote-cards`, {
        credentials: 'include',
      });
      
      console.log('[VoteCardsPage] Response status:', response.status);
      
      if (response.ok) {
        const data = await response.json();
        console.log('[VoteCardsPage] Received vote cards:', data);
        setVoteCards(data);
      } else {
        console.error('[VoteCardsPage] Failed to fetch vote cards, status:', response.status);
      }
    } catch (error) {
      console.error('[VoteCardsPage] Error fetching vote cards:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'published':
        return 'success';
      case 'closed':
        return 'default';
      default:
        return 'default';
    }
  };

  if (loading) {
    return <Typography>Loading...</Typography>;
  }

  return (
    <Box>
      <Typography variant="h4" component="h1" gutterBottom>
        Active Votes
      </Typography>
      <Typography paragraph color="text.secondary">
        Vote on matters affecting your local council area
      </Typography>

      {voteCards.length === 0 ? (
        <Card>
          <CardContent>
            <Typography>No active votes at the moment. Check back soon!</Typography>
          </CardContent>
        </Card>
      ) : (
        <Grid container spacing={3}>
          {voteCards.map((card) => (
            <Grid item xs={12} md={6} key={card.id}>
              <Card>
                <CardContent>
                  <Box sx={{ mb: 2 }}>
                    <Chip
                      label={card.status}
                      color={getStatusColor(card.status)}
                      size="small"
                    />
                  </Box>
                  <Typography variant="h6" component="h2" gutterBottom>
                    {card.title}
                  </Typography>
                  <Typography variant="body2" color="text.secondary" paragraph>
                    {card.description}
                  </Typography>
                  <Typography variant="caption" display="block">
                    Voting ends: {format(new Date(card.end_time), 'PPP')}
                  </Typography>
                </CardContent>
                <CardActions>
                  <Button
                    size="small"
                    onClick={() => navigate(`/vote-cards/${card.id}`)}
                  >
                    View & Vote
                  </Button>
                </CardActions>
              </Card>
            </Grid>
          ))}
        </Grid>
      )}
    </Box>
  );
}
