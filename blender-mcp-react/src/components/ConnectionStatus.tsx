// src/components/ConnectionStatus.tsx
import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Chip,
  Button,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  CircularProgress
} from '@mui/material';
import WifiIcon from '@mui/icons-material/Wifi';
import WifiOffIcon from '@mui/icons-material/WifiOff';
import RefreshIcon from '@mui/icons-material/Refresh';
import BlenderService from '../services/blenderService';

interface ConnectionStatusProps {
  blenderService: BlenderService;
}

const ConnectionStatus: React.FC<ConnectionStatusProps> = ({ blenderService }) => {
  const [ollamaConnected, setOllamaConnected] = useState(false);
  const [blenderConnected, setBlenderConnected] = useState(false);
  const [isChecking, setIsChecking] = useState(false);
  const [availableModels, setAvailableModels] = useState<string[]>([]);
  const [selectedModel, setSelectedModel] = useState<string>('llama3:latest');

  const checkConnections = async () => {
    setIsChecking(true);
    try {
      const ollamaStatus = await blenderService.testOllamaConnection();
      const blenderStatus = await blenderService.testBlenderConnection();
      
      setOllamaConnected(ollamaStatus);
      setBlenderConnected(blenderStatus);

      if (ollamaStatus) {
        const models = await blenderService.getOllamaModels();
        setAvailableModels(models);
      }
    } catch (error) {
      console.error('Error checking connections:', error);
      setOllamaConnected(false);
      setBlenderConnected(false);
    } finally {
      setIsChecking(false);
    }
  };

  const handleModelChange = (model: string) => {
    setSelectedModel(model);
    blenderService.setModel(model);
  };

  useEffect(() => {
    checkConnections();
    // Check connections every 30 seconds
    const interval = setInterval(checkConnections, 30000);
    return () => clearInterval(interval);
  }, [blenderService]);

  return (
    <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
      <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 2 }}>
        <Typography variant="h6">
          Connection Status
        </Typography>
        <Button
          onClick={checkConnections}
          disabled={isChecking}
          startIcon={isChecking ? <CircularProgress size={20} /> : <RefreshIcon />}
          size="small"
        >
          Refresh
        </Button>
      </Box>

      <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 2, mb: 2 }}>
        <Chip
          icon={ollamaConnected ? <WifiIcon /> : <WifiOffIcon />}
          label={`Ollama ${ollamaConnected ? 'Connected' : 'Disconnected'}`}
          color={ollamaConnected ? 'success' : 'error'}
        />
        
        <Chip
          icon={blenderConnected ? <WifiIcon /> : <WifiOffIcon />}
          label={`Blender MCP Server ${blenderConnected ? 'Connected' : 'Disconnected'}`}
          color={blenderConnected ? 'success' : 'error'}
        />
      </Box>

      {ollamaConnected && availableModels.length > 0 && (
        <FormControl size="small" sx={{ minWidth: 200 }}>
          <InputLabel>Ollama Model</InputLabel>
          <Select
            value={selectedModel}
            label="Ollama Model"
            onChange={(e) => handleModelChange(e.target.value)}
          >
            {availableModels.map((model) => (
              <MenuItem key={model} value={model}>
                {model}
              </MenuItem>
            ))}
          </Select>
        </FormControl>
      )}

      <Box sx={{ mt: 2 }}>
        <Typography variant="caption" color="textSecondary">
          • Ollama: {ollamaConnected ? 'http://localhost:11434' : 'Not connected'}
        </Typography>
        <br />
        <Typography variant="caption" color="textSecondary">
          • Blender MCP: {blenderConnected ? 'Connected via HTTP Bridge' : 'Not connected - check if Docker containers are running'}
        </Typography>
      </Box>
    </Paper>
  );
};

export default ConnectionStatus;
