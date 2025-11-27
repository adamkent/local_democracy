import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Typography,
  Box,
  Card,
  CardContent,
  Button,
  Radio,
  RadioGroup,
  FormControlLabel,
  FormControl,
  Alert,
  Chip,
} from '@mui/material';
import { format } from 'date-fns';

interface VoteOption {
  id: string;
  option_text: string;
  description?: string;
}

interface VoteCard {
  id: string;
  title: string;
  description: string;
  detailed_info?: string;
  start_time: string;
  end_time: string;
  status: string;
  options: VoteOption[];
}

export default function VoteCardDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [voteCard, setVoteCard] = useState<VoteCard | null>(null);
  const [selectedOption, setSelectedOption] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    fetchVoteCard();
  }, [id]);

  const fetchVoteCard = async () => {
    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/vote-cards/${id}`, {
        credentials: 'include',
      });

      if (response.ok) {
        const data = await response.json();
        setVoteCard(data);
      } else {
        setError('Failed to load vote card');
      }
    } catch (err) {
      setError('Failed to load vote card');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmitVote = async () => {
    if (!selectedOption) {
      setError('Please select an option');
      return;
    }

    setSubmitting(true);
    setError(null);

    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL}/votes/cast`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        credentials: 'include',
        body: JSON.stringify({
          vote_card_id: id,
          option_id: selectedOption,
        }),
      });

      if (response.ok) {
        setSuccess(true);
        setTimeout(() => navigate('/vote-cards'), 2000);
      } else {
        const data = await response.json();
        setError(data.detail || 'Failed to cast vote');
      }
    } catch (err) {
      setError('Failed to cast vote');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <Typography>Loading...</Typography>;
  }

  if (!voteCard) {
    return <Typography>Vote card not found</Typography>;
  }

  return (
    <Box>
      <Button onClick={() => navigate('/vote-cards')} sx={{ mb: 2 }}>
        ← Back to votes
      </Button>

      <Card>
        <CardContent>
          <Box sx={{ mb: 2 }}>
            <Chip label={voteCard.status} color="primary" size="small" />
          </Box>

          <Typography variant="h4" component="h1" gutterBottom>
            {voteCard.title}
          </Typography>

          <Typography variant="body1" paragraph>
            {voteCard.description}
          </Typography>

          {voteCard.detailed_info && (
            <Box sx={{ mb: 3, p: 2, backgroundColor: '#f3f2f1', borderRadius: 1 }}>
              <Typography variant="body2" style={{ whiteSpace: 'pre-wrap' }}>
                {voteCard.detailed_info}
              </Typography>
            </Box>
          )}

          <Typography variant="caption" display="block" sx={{ mb: 3 }}>
            Voting period: {format(new Date(voteCard.start_time), 'PPP')} -{' '}
            {format(new Date(voteCard.end_time), 'PPP')}
          </Typography>

          {success ? (
            <Alert severity="success" sx={{ mb: 3 }}>
              Your vote has been cast successfully! Redirecting...
            </Alert>
          ) : (
            <>
              {error && (
                <Alert severity="error" sx={{ mb: 3 }}>
                  {error}
                </Alert>
              )}

              <Typography variant="h6" gutterBottom>
                Cast your vote
              </Typography>

              <FormControl component="fieldset" fullWidth>
                <RadioGroup
                  value={selectedOption}
                  onChange={(e) => setSelectedOption(e.target.value)}
                >
                  {voteCard.options.map((option) => (
                    <Card key={option.id} sx={{ mb: 2 }}>
                      <CardContent>
                        <FormControlLabel
                          value={option.id}
                          control={<Radio />}
                          label={
                            <Box>
                              <Typography variant="body1">{option.option_text}</Typography>
                              {option.description && (
                                <Typography variant="body2" color="text.secondary">
                                  {option.description}
                                </Typography>
                              )}
                            </Box>
                          }
                        />
                      </CardContent>
                    </Card>
                  ))}
                </RadioGroup>
              </FormControl>

              <Button
                variant="contained"
                size="large"
                onClick={handleSubmitVote}
                disabled={!selectedOption || submitting}
                sx={{ mt: 3 }}
              >
                {submitting ? 'Submitting...' : 'Cast Vote'}
              </Button>
            </>
          )}
        </CardContent>
      </Card>
    </Box>
  );
}
