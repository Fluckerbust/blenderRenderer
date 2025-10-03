import React, { useState } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Typography,
  Box,
  Chip,
  LinearProgress,
  Alert,
  TextField,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider
} from '@mui/material';
import {
  CheckCircle,
  Error,
  Warning,
  AutoFixHigh,
  Refresh,
  Close
} from '@mui/icons-material';
import { AssetValidationResponse, ValidationResult } from '../services/blenderService';

interface ValidationDialogProps {
  open: boolean;
  onClose: () => void;
  validationData: AssetValidationResponse;
  onApprove: (feedback: string) => void;
  onRegenerate: (feedback: string) => void;
  onReject: (feedback: string) => void;
}

const ValidationDialog: React.FC<ValidationDialogProps> = ({
  open,
  onClose,
  validationData,
  onApprove,
  onRegenerate,
  onReject
}) => {
  const [feedback, setFeedback] = useState('');

  const getCompletenessColor = (completeness: number) => {
    if (completeness >= 80) return 'success';
    if (completeness >= 60) return 'warning';
    return 'error';
  };

  const getCompletenessIcon = (completeness: number) => {
    if (completeness >= 80) return <CheckCircle color="success" />;
    if (completeness >= 60) return <Warning color="warning" />;
    return <Error color="error" />;
  };

  const validation = validationData?.validation;
  const completeness = validation?.completeness || 0;

  return (
    <Dialog 
      open={open} 
      onClose={onClose}
      maxWidth="md"
      fullWidth
      PaperProps={{
        sx: { 
          minHeight: '60vh',
          bgcolor: 'background.paper'
        }
      }}
    >
      <DialogTitle>
        <Box display="flex" alignItems="center" gap={1}>
          {getCompletenessIcon(completeness)}
          <Typography variant="h6">
            Asset Validation Results
          </Typography>
          <Chip 
            label={`${completeness}% Complete`} 
            color={getCompletenessColor(completeness)}
            variant="outlined"
          />
        </Box>
      </DialogTitle>

      <DialogContent>
        <Box sx={{ mb: 3 }}>
          <Typography variant="body2" color="text.secondary" gutterBottom>
            {validationData?.message}
          </Typography>
          
          <Box sx={{ mt: 2, mb: 2 }}>
            <Typography variant="body2" gutterBottom>
              Completeness Score
            </Typography>
            <LinearProgress 
              variant="determinate" 
              value={completeness} 
              color={getCompletenessColor(completeness)}
              sx={{ height: 8, borderRadius: 4 }}
            />
            <Typography variant="caption" color="text.secondary">
              {completeness}% of expected components found
            </Typography>
          </Box>
        </Box>

        {validation?.issues && validation.issues.length > 0 && (
          <Box sx={{ mb: 3 }}>
            <Alert severity="warning" sx={{ mb: 2 }}>
              <Typography variant="h6" gutterBottom>
                Issues Found
              </Typography>
              <List dense>
                {validation.issues.map((issue, index) => (
                  <ListItem key={index} sx={{ px: 0 }}>
                    <ListItemIcon>
                      <Warning color="warning" />
                    </ListItemIcon>
                    <ListItemText primary={issue} />
                  </ListItem>
                ))}
              </List>
            </Alert>
          </Box>
        )}

        <Box sx={{ mb: 3 }}>
          <Typography variant="h6" gutterBottom>
            Asset Details
          </Typography>
          <Typography variant="body2">
            Objects Created: {validation?.object_count || 0}
          </Typography>
          {validationData?.user_feedback && (
            <Typography variant="body2" color="text.secondary">
              Previous Feedback: {validationData.user_feedback}
            </Typography>
          )}
        </Box>

        <Divider sx={{ my: 2 }} />

        <Box>
          <Typography variant="h6" gutterBottom>
            Your Feedback (Optional)
          </Typography>
          <TextField
            fullWidth
            multiline
            rows={3}
            value={feedback}
            onChange={(e) => setFeedback(e.target.value)}
            placeholder="Provide feedback for improvements, corrections, or notes..."
            variant="outlined"
          />
        </Box>
      </DialogContent>

      <DialogActions sx={{ p: 3, gap: 1 }}>
        <Button
          onClick={() => onReject(feedback)}
          color="error"
          variant="outlined"
          startIcon={<Close />}
        >
          Reject
        </Button>
        
        <Button
          onClick={() => onRegenerate(feedback)}
          color="warning"
          variant="outlined"
          startIcon={<Refresh />}
        >
          Regenerate
        </Button>
        
        <Button
          onClick={() => onApprove(feedback)}
          color="success"
          variant="contained"
          startIcon={<CheckCircle />}
        >
          Approve & Add
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default ValidationDialog;
