import { useState, useEffect } from 'react';
import {
  Typography,
  Box,
  Button,
  Paper,
  Radio,
  RadioGroup,
  FormControlLabel,
  FormControl,
  CircularProgress,
  Alert,
  Chip,
} from '@mui/material';
import { useParams, useNavigate } from 'react-router-dom';
import { format } from 'date-fns';

interface VoteOption {
  id: string;
  text: string;
  vote_count?: number;
}

interface VoteCard {
  id: string;
  title: string;
  description: string;
  start_time: string;
  end_time: string;
  status: string;
  options: VoteOption[];
  user_has_voted?: boolean;
  user_vote_option_id?: string;
}

export default function VoteDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [voteCard, setVoteCard] = useState<VoteCard | null>(null);
  const [selectedOption, setSelectedOption] = useState('');
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  useEffect(() => {
    fetchVoteCard();
  }, [id]);

  const fetchVoteCard = async () => {
    try {
      console.log('[VoteDetail] Fetching vote card:', id);
      const response = await fetch(`${import.meta.env.VITE_API_URL}/vote-cards/${id}`, {
        credentials: 'include',
      });

      if (response.ok) {
        const data = await response.json();
        console.log('[VoteDetail] Vote card data:', data);
        setVoteCard(data);
        if (data.user_vote_option_id) {
          setSelectedOption(data.user_vote_option_id);
        }
      } else {
        setError('Failed to load vote details');
      }
    } catch (err) {
      console.error('[VoteDetail] Error:', err);
      setError('Failed to load vote details');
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
    setError('');

    try {
      console.log('[VoteDetail] Submitting vote:', { vote_card_id: id, option_id: selectedOption });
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
        console.log('[VoteDetail] Vote submitted successfully');
        setSuccess(true);
        // Refresh to show updated state
        setTimeout(() => {
          fetchVoteCard();
          setSuccess(false);
        }, 2000);
      } else {
        const errorData = await response.json();
        setError(errorData.detail || 'Failed to submit vote');
      }
    } catch (err: any) {
      console.error('[VoteDetail] Submit error:', err);
      setError(err.message || 'Failed to submit vote');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: 'flex', justifyContent: 'center', mt: 8 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (!voteCard) {
    return (
      <Box sx={{ mt: 4 }}>
        <Alert severity="error">Vote not found</Alert>
        <Button onClick={() => navigate('/vote-cards')} sx={{ mt: 2 }}>
          Back to Votes
        </Button>
      </Box>
    );
  }

  const isOpen = voteCard.status === 'published';
  const isClosed = voteCard.status === 'closed';

  return (
    <Box>
      <Button onClick={() => navigate('/vote-cards')} sx={{ mb: 2 }}>
        ← Back to Votes
      </Button>

      <Paper sx={{ p: 4 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', mb: 2 }}>
          <Typography variant="h4" component="h1">
            {voteCard.title}
          </Typography>
          <Chip
            label={voteCard.status}
            color={isOpen ? 'success' : isClosed ? 'error' : 'default'}
          />
        </Box>

        <Typography variant="body1" paragraph sx={{ whiteSpace: 'pre-wrap' }}>
          {voteCard.description}
        </Typography>

        <Box sx={{ mb: 3 }}>
          <Typography variant="body2" color="text.secondary">
            Voting Period: {format(new Date(voteCard.start_time), 'PPp')} - {format(new Date(voteCard.end_time), 'PPp')}
          </Typography>
        </Box>

        {error && (
          <Alert severity="error" sx={{ mb: 2 }}>
            {error}
          </Alert>
        )}

        {success && (
          <Alert severity="success" sx={{ mb: 2 }}>
            Your vote has been recorded successfully!
          </Alert>
        )}

        {voteCard.user_has_voted && !success && (
          <Alert severity="info" sx={{ mb: 2 }}>
            You have already voted on this issue.
          </Alert>
        )}

        {isOpen && (
          <>
            <Typography variant="h6" sx={{ mt: 3, mb: 2 }}>
              Cast Your Vote
            </Typography>

            <FormControl component="fieldset" fullWidth>
              <RadioGroup
                value={selectedOption}
                onChange={(e) => setSelectedOption(e.target.value)}
              >
                {voteCard.options.map((option) => (
                  <FormControlLabel
                    key={option.id}
                    value={option.id}
                    control={<Radio />}
                    label={option.text}
                    disabled={voteCard.user_has_voted || submitting}
                  />
                ))}
              </RadioGroup>
            </FormControl>

            <Button
              variant="contained"
              size="large"
              onClick={handleSubmitVote}
              disabled={!selectedOption || voteCard.user_has_voted || submitting}
              sx={{ mt: 3 }}
            >
              {submitting ? <CircularProgress size={24} /> : voteCard.user_has_voted ? 'Already Voted' : 'Submit Vote'}
            </Button>
          </>
        )}

        {isClosed && (
          <>
            <Typography variant="h6" sx={{ mt: 3, mb: 2 }}>
              Results
            </Typography>

            {voteCard.options.map((option) => {
              const totalVotes = voteCard.options.reduce((sum, opt) => sum + (opt.vote_count || 0), 0);
              const percentage = totalVotes > 0 ? ((option.vote_count || 0) / totalVotes * 100).toFixed(1) : '0.0';

              return (
                <Box key={option.id} sx={{ mb: 2 }}>
                  <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
                    <Typography>{option.text}</Typography>
                    <Typography fontWeight="bold">
                      {option.vote_count || 0} votes ({percentage}%)
                    </Typography>
                  </Box>
                  <Box
                    sx={{
                      width: '100%',
                      height: 24,
                      bgcolor: 'grey.200',
                      borderRadius: 1,
                      overflow: 'hidden',
                    }}
                  >
                    <Box
                      sx={{
                        width: `${percentage}%`,
                        height: '100%',
                        bgcolor: 'primary.main',
                        transition: 'width 0.3s ease',
                      }}
                    />
                  </Box>
                </Box>
              );
            })}

            <Typography variant="body2" color="text.secondary" sx={{ mt: 2 }}>
              Total votes: {voteCard.options.reduce((sum, opt) => sum + (opt.vote_count || 0), 0)}
            </Typography>
          </>
        )}

        {!isOpen && !isClosed && (
          <Alert severity="info" sx={{ mt: 2 }}>
            This vote is not yet open for voting.
          </Alert>
        )}
      </Paper>
    </Box>
  );
}
