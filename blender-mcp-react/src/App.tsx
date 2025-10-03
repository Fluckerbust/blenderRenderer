import React, { useState, useEffect } from 'react';
import {
  Container,
  CssBaseline,
  AppBar,  
  Toolbar,
  Typography,
  Box,
  ThemeProvider,
  createTheme,
  Tabs,
  Tab,
  Fab,
  Tooltip
} from '@mui/material';
import { Visibility } from '@mui/icons-material';
import PromptInput from './components/PromptInput';
import ResponseDisplay from './components/ResponseDisplay';
import ConnectionStatus from './components/ConnectionStatus';
import QuickActions from './components/QuickActions';
import LogViewer from './components/LogViewer';
import ValidationDialog from './components/ValidationDialog';
import ValidationPreviewDialog from './components/ValidationPreviewDialog';
import BlenderService, { BlenderResponse, AssetValidationResponse } from './services/blenderService';
import validationPreviewService, { AssetData } from './services/validationPreviewService';

// Create a theme
const theme = createTheme({
  palette: {
    mode: 'light',
    primary: {
      main: '#1976d2',
    },
    secondary: {
      main: '#f57c00',
    },
  },
});

function App() {
  const [blenderService] = useState(() => new BlenderService());
  const [responses, setResponses] = useState<BlenderResponse[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentTab, setCurrentTab] = useState(0);
  const [validationData, setValidationData] = useState<AssetValidationResponse | null>(null);
  const [showValidationDialog, setShowValidationDialog] = useState(false);
  
  // New validation preview state
  const [showValidationPreview, setShowValidationPreview] = useState(false);
  const [previewAssetData, setPreviewAssetData] = useState<AssetData | null>(null);

  const handleSendPrompt = async (prompt: string) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await blenderService.sendPrompt(prompt);
      setResponses(prev => [...prev, response]);
      
      // If response contains asset data, offer validation preview
      if (response.success && (response as any).asset_data) {
        const responseData = response as any;
        const assetData: AssetData = {
          type: responseData.asset_data.type || 'mesh',
          vertices: responseData.asset_data.vertices,
          faces: responseData.asset_data.faces,
          name: responseData.asset_data.name || prompt.substring(0, 30)
        };
        
        setPreviewAssetData(assetData);
        setShowValidationPreview(true);
      }
    } catch (error: any) {
      setError(error.message);
      console.error('Error sending prompt:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleQuickAction = async (action: string) => {
    await handleSendPrompt(action);
  };

  const handleValidationApprove = async (feedback: string) => {
    if (validationData) {
      const response: BlenderResponse = {
        success: true,
        result: `Asset approved: ${validationData.message}${feedback ? `\nFeedback: ${feedback}` : ''}`,
        timestamp: new Date(),
        user_approved: true,
        user_feedback: feedback
      };
      setResponses(prev => [...prev, response]);
    }
    setShowValidationDialog(false);
    setValidationData(null);
  };

  const handleValidationRegenerate = async (feedback: string) => {
    if (validationData) {
      const response: BlenderResponse = {
        success: false,
        result: `Asset regeneration requested: ${validationData.message}${feedback ? `\nFeedback: ${feedback}` : ''}`,
        timestamp: new Date(),
        user_feedback: feedback
      };
      setResponses(prev => [...prev, response]);
    }
    setShowValidationDialog(false);
    setValidationData(null);
  };

  const handleValidationReject = async (feedback: string) => {
    if (validationData) {
      const response: BlenderResponse = {
        success: false,
        result: `Asset rejected: ${validationData.message}${feedback ? `\nFeedback: ${feedback}` : ''}`,
        timestamp: new Date(),
        user_feedback: feedback
      };
      setResponses(prev => [...prev, response]);
    }
    setShowValidationDialog(false);
    setValidationData(null);
  };

  // New validation preview handlers
  const handleProceedToBlender = async (assetData: AssetData) => {
    setIsLoading(true);
    setError(null);
    
    try {
      // Send validated asset data to Blender
      const response = await blenderService.sendPrompt(
        `Create asset: ${JSON.stringify(assetData)}`
      );
      setResponses(prev => [...prev, {
        success: true,
        result: `Asset sent to Blender after validation: ${assetData.name}`,
        timestamp: new Date()
      }]);
    } catch (error: any) {
      setError(error.message);
      console.error('Error sending to Blender:', error);
    } finally {
      setIsLoading(false);
      setShowValidationPreview(false);
      setPreviewAssetData(null);
    }
  };

  const openValidationPreview = (assetData?: AssetData) => {
    if (assetData) {
      setPreviewAssetData(assetData);
    } else {
      // Create sample asset data for testing
      setPreviewAssetData({
        type: 'mesh',
        name: 'Sample Cube',
        vertices: [
          [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
          [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]
        ],
        faces: [
          [0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4],
          [2, 3, 7, 6], [0, 3, 7, 4], [1, 2, 6, 5]
        ]
      });
    }
    setShowValidationPreview(true);
  };

  const handleAutonomousAction = async (prompt: string) => {
    setIsLoading(true);
    setError(null);
    
    try {
      const response = await blenderService.createAutonomousAsset(prompt);
      setResponses(prev => [...prev, response]);
    } catch (error: any) {
      setError(error.message);
      console.error('Error with autonomous asset generation:', error);
    } finally {
      setIsLoading(false);
    }
  };

  // Load response history on component mount
  useEffect(() => {
    const history = blenderService.getResponseHistory();
    setResponses(history);
  }, [blenderService]);

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AppBar position="static">
        <Toolbar>
          <Typography variant="h6" component="div">
            Blender MCP Control Panel
          </Typography>
        </Toolbar>
      </AppBar>
      
      <Container maxWidth="lg" sx={{ mt: 3, mb: 3 }}>
        <ConnectionStatus blenderService={blenderService} />
        
        <Box sx={{ borderBottom: 1, borderColor: 'divider', mb: 3 }}>
          <Tabs value={currentTab} onChange={(_, newValue) => setCurrentTab(newValue)}>
            <Tab label="Blender Control" />
            <Tab label="System Logs" />
          </Tabs>
        </Box>
        
        {currentTab === 0 && (
          <>
            <PromptInput 
              onSendPrompt={handleSendPrompt}
              isLoading={isLoading}
              error={error}
            />
            
            <QuickActions 
              onExecuteAction={handleQuickAction}
              onAutonomousAction={handleAutonomousAction}
              isLoading={isLoading}
            />
            
            <ResponseDisplay responses={responses} />

            <ValidationDialog
              open={showValidationDialog}
              onClose={() => setShowValidationDialog(false)}
              validationData={validationData!}
              onApprove={handleValidationApprove}
              onRegenerate={handleValidationRegenerate}
              onReject={handleValidationReject}
            />

            <ValidationPreviewDialog
              open={showValidationPreview}
              onClose={() => setShowValidationPreview(false)}
              onProceedToBlender={handleProceedToBlender}
              assetData={previewAssetData}
              title="Asset Validation & Preview"
            />
            
            <Box sx={{ mt: 4, p: 2, backgroundColor: 'background.paper', borderRadius: 1 }}>
              <Typography variant="body2" color="textSecondary" align="center">
                This interface communicates with your Blender MCP server via Ollama AI.
                <br />
                Make sure Ollama is running at http://localhost:11434 and the Blender addon is installed.
                <br />
                Validation server (port 9877) and Preview server (port 9878) provide asset quality checks.
              </Typography>
            </Box>
          </>
        )}
        
        {currentTab === 1 && (
          <LogViewer bridgeUrl="http://localhost:5001" />
        )}

        {/* Floating Action Button for quick validation preview */}
        <Tooltip title="Open Validation Preview">
          <Fab
            color="secondary"
            aria-label="validation preview"
            sx={{
              position: 'fixed',
              bottom: 16,
              right: 16,
            }}
            onClick={() => openValidationPreview()}
          >
            <Visibility />
          </Fab>
        </Tooltip>
      </Container>
    </ThemeProvider>
  );
}

export default App;
