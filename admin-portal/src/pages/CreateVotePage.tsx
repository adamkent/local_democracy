import { Typography, Box, Container, AppBar, Toolbar, Paper } from '@mui/material';

export default function CreateVotePage() {
  return (
    <Box>
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6">
            Council Admin Portal
          </Typography>
        </Toolbar>
      </AppBar>
      <Container sx={{ mt: 4 }}>
        <Paper sx={{ p: 4 }}>
          <Typography variant="h4" gutterBottom>
            Create New Vote
          </Typography>
          <Typography>
            Vote creation form will be implemented here.
          </Typography>
        </Paper>
      </Container>
    </Box>
  );
}
