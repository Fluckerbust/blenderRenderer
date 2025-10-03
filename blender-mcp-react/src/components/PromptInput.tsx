// src/components/PromptInput.tsx
import React, { useState } from 'react';
import {
  Box,
  TextField,
  Button,
  Paper,
  Typography,
  CircularProgress,
  Alert
} from '@mui/material';
import SendIcon from '@mui/icons-material/Send';

interface PromptInputProps {
  onSendPrompt: (prompt: string) => Promise<void>;
  isLoading: boolean;
  error: string | null;
}

const PromptInput: React.FC<PromptInputProps> = ({ onSendPrompt, isLoading, error }) => {
  const [prompt, setPrompt] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (prompt.trim() && !isLoading) {
      await onSendPrompt(prompt.trim());
      setPrompt('');
    }
  };

  const examples = [
    "Create a cube and move it to position (2, 0, 1)",
    "Add a sphere and make it red",
    "Rotate the selected object 45 degrees on the Z axis",
    "Render the current scene",
    "Get information about the current scene"
  ];

  return (
    <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
      <Typography variant="h6" gutterBottom>
        Send Command to Blender
      </Typography>
      
      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <form onSubmit={handleSubmit}>
        <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
          <TextField
            fullWidth
            multiline
            rows={3}
            variant="outlined"
            placeholder="Enter your Blender command or natural language prompt..."
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            disabled={isLoading}
          />
          <Button
            type="submit"
            variant="contained"
            disabled={!prompt.trim() || isLoading}
            sx={{ minWidth: 120, height: 'fit-content' }}
            startIcon={isLoading ? <CircularProgress size={20} /> : <SendIcon />}
          >
            {isLoading ? 'Sending...' : 'Send'}
          </Button>
        </Box>
      </form>

      <Typography variant="subtitle2" color="textSecondary" gutterBottom>
        Example prompts:
      </Typography>
      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
        {examples.map((example, index) => (
          <Button
            key={index}
            size="small"
            variant="outlined"
            onClick={() => setPrompt(example)}
            disabled={isLoading}
            sx={{ fontSize: '0.75rem' }}
          >
            {example}
          </Button>
        ))}
      </Box>
    </Paper>
  );
};

export default PromptInput;
