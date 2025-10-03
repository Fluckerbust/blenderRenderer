// src/components/QuickActions.tsx
import React from 'react';
import {
  Box,
  Paper,
  Typography,
  Button,
  ButtonGroup,
  Chip
} from '@mui/material';
import CubeIcon from '@mui/icons-material/Crop54';
import SphereIcon from '@mui/icons-material/Circle';
import CameraIcon from '@mui/icons-material/CameraAlt';
import LightIcon from '@mui/icons-material/WbIncandescent';
import InfoIcon from '@mui/icons-material/Info';
import PlayArrowIcon from '@mui/icons-material/PlayArrow';
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome';
import NatureIcon from '@mui/icons-material/Nature';
import ChairIcon from '@mui/icons-material/Chair';
import AccountBalanceIcon from '@mui/icons-material/AccountBalance';
import VerifiedIcon from '@mui/icons-material/Verified';
import RuleIcon from '@mui/icons-material/Rule';

interface QuickActionsProps {
  onExecuteAction: (action: string) => Promise<void>;
  onAutonomousAction?: (prompt: string) => Promise<void>;
  isLoading: boolean;
}

const QuickActions: React.FC<QuickActionsProps> = ({ 
  onExecuteAction, 
  onAutonomousAction, 
  isLoading 
}) => {
  const validationActions = [
    { label: 'Tree + Validation', prompt: 'Create a detailed tree with branches and leaves', icon: <NatureIcon /> },
    { label: 'Airplane + Validation', prompt: 'Create a simple airplane model', icon: <PlayArrowIcon /> },
    { label: 'Car + Validation', prompt: 'Create a basic car model', icon: <ChairIcon /> }
  ];

  const autonomousActions = [
    { label: 'Gnarled Tree', prompt: 'Create a beautiful gnarled oak tree', icon: <NatureIcon /> },
    { label: 'Rustic Table', prompt: 'Create a rustic wooden dining table', icon: <ChairIcon /> },
    { label: 'Ancient Column', prompt: 'Create an ancient Greek column with weathering', icon: <AccountBalanceIcon /> },
    { label: 'Forest Scene', prompt: 'Create a forest scene with multiple trees and rocks', icon: <NatureIcon /> }
  ];

  const objectActions = [
    { label: 'Add Cube', action: 'Create a cube object', icon: <CubeIcon /> },
    { label: 'Add Sphere', action: 'Create a sphere object', icon: <SphereIcon /> },
    { label: 'Add Camera', action: 'Add a camera to the scene', icon: <CameraIcon /> },
    { label: 'Add Light', action: 'Add a light source to the scene', icon: <LightIcon /> }
  ];

  const sceneActions = [
    { label: 'Scene Info', action: 'Get information about the current scene', icon: <InfoIcon /> },
    { label: 'Render Image', action: 'Render the current scene', icon: <PlayArrowIcon /> }
  ];

  const transformActions = [
    { label: 'Move Up', action: 'Move the selected object up by 2 units' },
    { label: 'Rotate 45°', action: 'Rotate the selected object 45 degrees on the Z axis' },
    { label: 'Scale 2x', action: 'Scale the selected object by 2' },
    { label: 'Reset Transform', action: 'Reset the selected object to origin with no rotation and scale of 1' }
  ];

  return (
    <Paper elevation={3} sx={{ p: 3, mb: 3 }}>
      <Typography variant="h6" gutterBottom>
        Quick Actions
      </Typography>

      {onAutonomousAction && (
        <Box sx={{ mb: 3 }}>
          <Typography variant="subtitle2" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <AutoAwesomeIcon color="primary" />
            Autonomous Asset Generation
            <Chip label="AI Powered" size="small" color="primary" />
          </Typography>
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
            {autonomousActions.map((item, index) => (
              <Button
                key={index}
                variant="contained"
                color="primary"
                onClick={() => onAutonomousAction(item.prompt)}
                disabled={isLoading}
                startIcon={item.icon}
                size="small"
                sx={{ 
                  minWidth: 140, 
                  background: 'linear-gradient(45deg, #2196F3 30%, #21CBF3 90%)',
                  '&:hover': {
                    background: 'linear-gradient(45deg, #1976D2 30%, #0288D1 90%)'
                  }
                }}
              >
                {item.label}
              </Button>
            ))}
          </Box>
        </Box>
      )}

      {onAutonomousAction && (
        <Box sx={{ mb: 3 }}>
          <Typography variant="subtitle2" gutterBottom sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <VerifiedIcon color="secondary" />
            Create with Validation
            <Chip label="Preview & Approve" size="small" color="secondary" />
          </Typography>
          <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
            {validationActions.map((item, index) => (
              <Button
                key={index}
                variant="contained"
                color="secondary"
                onClick={() => onAutonomousAction && onAutonomousAction(item.prompt)}
                disabled={isLoading}
                startIcon={item.icon}
                size="small"
                sx={{ 
                  minWidth: 160, 
                  background: 'linear-gradient(45deg, #9C27B0 30%, #E1BEE7 90%)',
                  '&:hover': {
                    background: 'linear-gradient(45deg, #7B1FA2 30%, #CE93D8 90%)'
                  }
                }}
              >
                {item.label}
              </Button>
            ))}
          </Box>
        </Box>
      )}

      <Box sx={{ mb: 3 }}>
        <Typography variant="subtitle2" gutterBottom>
          Create Objects
        </Typography>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
          {objectActions.map((item, index) => (
            <Button
              key={index}
              variant="outlined"
              onClick={() => onExecuteAction(item.action)}
              disabled={isLoading}
              startIcon={item.icon}
              size="small"
              sx={{ minWidth: 120 }}
            >
              {item.label}
            </Button>
          ))}
        </Box>
      </Box>

      <Box sx={{ mb: 3 }}>
        <Typography variant="subtitle2" gutterBottom>
          Transform Object
        </Typography>
        <ButtonGroup variant="outlined" size="small" sx={{ flexWrap: 'wrap' }}>
          {transformActions.map((item, index) => (
            <Button
              key={index}
              onClick={() => onExecuteAction(item.action)}
              disabled={isLoading}
            >
              {item.label}
            </Button>
          ))}
        </ButtonGroup>
      </Box>

      <Box>
        <Typography variant="subtitle2" gutterBottom>
          Scene Operations
        </Typography>
        <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
          {sceneActions.map((item, index) => (
            <Button
              key={index}
              variant="contained"
              onClick={() => onExecuteAction(item.action)}
              disabled={isLoading}
              startIcon={item.icon}
              size="small"
              sx={{ minWidth: 140 }}
            >
              {item.label}
            </Button>
          ))}
        </Box>
      </Box>

      <Box sx={{ mt: 2 }}>
        <Typography variant="caption" color="textSecondary">
          Click any action to send the command to Blender via Ollama AI
        </Typography>
      </Box>
    </Paper>
  );
};

export default QuickActions;
