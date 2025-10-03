// src/components/ResponseDisplay.tsx
import React from 'react';
import {
  Box,
  Paper,
  Typography,
  Chip,
  List,
  ListItem,
  ListItemText,
  Divider,
  Alert
} from '@mui/material';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import ErrorIcon from '@mui/icons-material/Error';
import { BlenderResponse } from '../services/blenderService';

interface ResponseDisplayProps {
  responses: BlenderResponse[];
}

const ResponseDisplay: React.FC<ResponseDisplayProps> = ({ responses }) => {
  if (responses.length === 0) {
    return (
      <Paper elevation={3} sx={{ p: 3 }}>
        <Typography variant="h6" gutterBottom>
          Response History
        </Typography>
        <Typography color="textSecondary">
          No responses yet. Send a command to see results here.
        </Typography>
      </Paper>
    );
  }

  return (
    <Paper elevation={3} sx={{ p: 3 }}>
      <Typography variant="h6" gutterBottom>
        Response History ({responses.length})
      </Typography>
      
      <List>
        {responses.slice().reverse().map((response, index) => (
          <React.Fragment key={responses.length - index - 1}>
            <ListItem alignItems="flex-start">
              <ListItemText
                primary={
                  <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                    <Chip
                      icon={response.success ? <CheckCircleIcon /> : <ErrorIcon />}
                      label={response.success ? 'Success' : 'Error'}
                      color={response.success ? 'success' : 'error'}
                      size="small"
                    />
                    <Typography variant="caption" color="textSecondary">
                      {response.timestamp.toLocaleTimeString()}
                    </Typography>
                  </Box>
                }
                secondary={
                  <Box>
                    {response.success ? (
                      <Typography variant="body2" sx={{ whiteSpace: 'pre-wrap' }}>
                        {response.result}
                      </Typography>
                    ) : (
                      <Alert severity="error" sx={{ mt: 1 }}>
                        {response.error}
                      </Alert>
                    )}
                  </Box>
                }
              />
            </ListItem>
            {index < responses.length - 1 && <Divider />}
          </React.Fragment>
        ))}
      </List>
    </Paper>
  );
};

export default ResponseDisplay;
