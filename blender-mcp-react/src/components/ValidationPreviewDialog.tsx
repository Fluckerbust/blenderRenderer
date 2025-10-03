import React, { useState, useEffect } from 'react';
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Button,
  Box,
  Typography,
  Paper,
  Chip,
  Card,
  CardContent,
  CardActions,
  IconButton,
  Tooltip,
  CircularProgress,
  Alert,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Divider,
  Switch,
  FormControlLabel
} from '@mui/material';
import {
  CheckCircle,
  Error,
  Warning,
  Preview,
  Send,
  Refresh,
  Download,
  Visibility,
  VisibilityOff,
  Speed,
  HighQuality,
  AccessTime
} from '@mui/icons-material';
import axios from 'axios';

interface ValidationResult {
  valid: boolean;
  errors: string[];
  warnings: string[];
  metrics: Record<string, any>;
  preview_url?: string;
  processing_time: number;
}

interface PreviewResult {
  success: boolean;
  preview_url?: string;
  error?: string;
  processing_time: number;
}

interface AssetData {
  type: string;
  vertices?: number[][];
  faces?: number[][];
  name?: string;
  [key: string]: any;
}

interface ValidationPreviewDialogProps {
  open: boolean;
  onClose: () => void;
  onProceedToBlender: (assetData: AssetData) => void;
  assetData: AssetData | null;
  title?: string;
}

const VALIDATION_SERVER_URL = process.env.REACT_APP_VALIDATION_URL || 'http://localhost:9877';

export const ValidationPreviewDialog: React.FC<ValidationPreviewDialogProps> = ({
  open,
  onClose,
  onProceedToBlender,
  assetData,
  title = "Asset Validation & Preview"
}) => {
  const [validationResult, setValidationResult] = useState<ValidationResult | null>(null);
  const [previewResult, setPreviewResult] = useState<PreviewResult | null>(null);
  const [validationLoading, setValidationLoading] = useState(false);
  const [previewLoading, setPreviewLoading] = useState(false);
  const [autoValidation, setAutoValidation] = useState(true);
  const [showAdvancedMetrics, setShowAdvancedMetrics] = useState(false);
  const [previewQuality, setPreviewQuality] = useState<'low' | 'medium' | 'high'>('medium');

  // Auto-validate when asset data changes
  useEffect(() => {
    if (open && assetData && autoValidation) {
      validateAsset();
    }
  }, [open, assetData, autoValidation]);

  const validateAsset = async () => {
    if (!assetData) return;

    setValidationLoading(true);
    try {
      const response = await axios.post(`${VALIDATION_SERVER_URL}/validate/asset`, {
        asset_data: assetData,
        validation_rules: {},
        generate_preview: false
      }, {
        timeout: 30000
      });

      setValidationResult(response.data);
    } catch (error: any) {
      console.error('Validation failed:', error);
      setValidationResult({
        valid: false,
        errors: [`Validation server error: ${error.message}`],
        warnings: [],
        metrics: {},
        processing_time: 0
      });
    } finally {
      setValidationLoading(false);
    }
  };

  const generatePreview = async (quality: 'low' | 'medium' | 'high' = previewQuality) => {
    if (!assetData) return;

    setPreviewLoading(true);
    try {
      // Use validation server for preview generation instead of separate preview server
      const response = await axios.post(`${VALIDATION_SERVER_URL}/generate/preview`, {
        asset_data: assetData,
        preview_settings: {
          quality: quality,
          width: quality === 'low' ? 256 : quality === 'medium' ? 512 : 1024,
          height: quality === 'low' ? 256 : quality === 'medium' ? 512 : 1024,
          samples: quality === 'low' ? 8 : quality === 'medium' ? 32 : 64
        }
      }, {
        timeout: 30000
      });

      setPreviewResult(response.data);
    } catch (error: any) {
      console.error('Preview generation failed:', error);
      setPreviewResult({
        success: false,
        error: `Preview server error: ${error.message}`,
        processing_time: 0
      });
    } finally {
      setPreviewLoading(false);
    }
  };

  const handleProceedToBlender = () => {
    if (assetData && validationResult?.valid) {
      onProceedToBlender(assetData);
      onClose();
    }
  };

  const getValidationIcon = () => {
    if (validationLoading) return <CircularProgress size={20} />;
    if (!validationResult) return <Warning color="warning" />;
    return validationResult.valid ? <CheckCircle color="success" /> : <Error color="error" />;
  };

  const getValidationColor = () => {
    if (!validationResult) return 'warning';
    return validationResult.valid ? 'success' : 'error';
  };

  const formatMetric = (key: string, value: any): string => {
    if (typeof value === 'number') {
      if (key.includes('time')) return `${value.toFixed(2)}ms`;
      if (key.includes('count')) return value.toLocaleString();
      if (key.includes('size') || key.includes('area')) return value.toFixed(2);
      return value.toString();
    }
    if (typeof value === 'boolean') return value ? 'Yes' : 'No';
    if (Array.isArray(value)) return `[${value.length} items]`;
    return String(value);
  };

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="lg"
      fullWidth
      PaperProps={{
        sx: { minHeight: '70vh' }
      }}
    >
      <DialogTitle>
        <Box display="flex" alignItems="center" gap={1}>
          {getValidationIcon()}
          <Typography variant="h6">{title}</Typography>
          <Box flexGrow={1} />
          <FormControlLabel
            control={
              <Switch
                checked={autoValidation}
                onChange={(e) => setAutoValidation(e.target.checked)}
                size="small"
              />
            }
            label="Auto-validate"
          />
        </Box>
      </DialogTitle>

      <DialogContent>
        <Box sx={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
          {/* Asset Information */}
          <Box sx={{ display: 'flex', gap: 3, flexWrap: 'wrap' }}>
            <Box sx={{ flex: 1, minWidth: 300 }}>
              <Card>
                <CardContent>
                  <Typography variant="h6" gutterBottom>
                    Asset Information
                  </Typography>
                  {assetData && (
                    <List dense>
                      <ListItem>
                        <ListItemText primary="Type" secondary={assetData.type} />
                      </ListItem>
                    {assetData.name && (
                      <ListItem>
                        <ListItemText primary="Name" secondary={assetData.name} />
                      </ListItem>
                    )}
                    {assetData.vertices && (
                      <ListItem>
                        <ListItemText 
                          primary="Vertices" 
                          secondary={assetData.vertices.length.toLocaleString()} 
                        />
                      </ListItem>
                    )}
                    {assetData.faces && (
                      <ListItem>
                        <ListItemText 
                          primary="Faces" 
                          secondary={assetData.faces.length.toLocaleString()} 
                        />
                      </ListItem>
                    )}
                  </List>
                )}
              </CardContent>
              <CardActions>
                <Button
                  startIcon={<Refresh />}
                  onClick={validateAsset}
                  disabled={validationLoading || !assetData}
                  size="small"
                >
                  {validationLoading ? 'Validating...' : 'Validate'}
                </Button>
              </CardActions>
            </Card>
          </Box>

          {/* Validation Results */}
          <Box sx={{ flex: 1, minWidth: 300 }}>
            <Card>
              <CardContent>
                <Box display="flex" alignItems="center" gap={1} mb={2}>
                  <Typography variant="h6">Validation Results</Typography>
                  {validationResult && (
                    <Chip
                      label={validationResult.valid ? 'Valid' : 'Invalid'}
                      color={getValidationColor()}
                      size="small"
                    />
                  )}
                </Box>

                {validationLoading ? (
                  <Box display="flex" justifyContent="center" p={2}>
                    <CircularProgress />
                  </Box>
                ) : validationResult ? (
                  <>
                    {/* Errors */}
                    {validationResult.errors.length > 0 && (
                      <Alert severity="error" sx={{ mb: 1 }}>
                        <Typography variant="subtitle2">Errors:</Typography>
                        <ul style={{ margin: 0, paddingLeft: 20 }}>
                          {validationResult.errors.map((error, index) => (
                            <li key={index}>{error}</li>
                          ))}
                        </ul>
                      </Alert>
                    )}

                    {/* Warnings */}
                    {validationResult.warnings.length > 0 && (
                      <Alert severity="warning" sx={{ mb: 1 }}>
                        <Typography variant="subtitle2">Warnings:</Typography>
                        <ul style={{ margin: 0, paddingLeft: 20 }}>
                          {validationResult.warnings.map((warning, index) => (
                            <li key={index}>{warning}</li>
                          ))}
                        </ul>
                      </Alert>
                    )}

                    {/* Metrics */}
                    {Object.keys(validationResult.metrics).length > 0 && (
                      <Box>
                        <Box display="flex" alignItems="center" gap={1} mb={1}>
                          <Typography variant="subtitle2">Metrics</Typography>
                          <IconButton
                            size="small"
                            onClick={() => setShowAdvancedMetrics(!showAdvancedMetrics)}
                          >
                            {showAdvancedMetrics ? <VisibilityOff /> : <Visibility />}
                          </IconButton>
                        </Box>
                        <Paper variant="outlined" sx={{ p: 1 }}>
                          {Object.entries(validationResult.metrics)
                            .filter(([key]) => showAdvancedMetrics || ['vertex_count', 'face_count', 'processing_time'].includes(key))
                            .map(([key, value]) => (
                              <Typography key={key} variant="body2">
                                {key.replace(/_/g, ' ')}: {formatMetric(key, value)}
                              </Typography>
                            ))}
                        </Paper>
                      </Box>
                    )}
                  </>
                ) : (
                  <Typography color="text.secondary">
                    Click "Validate" to check asset quality
                  </Typography>
                )}
              </CardContent>
            </Card>
          </Box>
          </Box>

          {/* Preview Generation */}
          <Box>
            <Card>
              <CardContent>
                <Box display="flex" alignItems="center" gap={1} mb={2}>
                  <Typography variant="h6">Preview Generation</Typography>
                  <Box flexGrow={1} />
                  <Tooltip title="Quick Preview">
                    <IconButton
                      onClick={() => generatePreview('low')}
                      disabled={previewLoading || !assetData}
                      color="primary"
                    >
                      <Speed />
                    </IconButton>
                  </Tooltip>
                  <Tooltip title="Standard Preview">
                    <IconButton
                      onClick={() => generatePreview('medium')}
                      disabled={previewLoading || !assetData}
                      color="primary"
                    >
                      <Preview />
                    </IconButton>
                  </Tooltip>
                  <Tooltip title="High Quality Preview">
                    <IconButton
                      onClick={() => generatePreview('high')}
                      disabled={previewLoading || !assetData}
                      color="primary"
                    >
                      <HighQuality />
                    </IconButton>
                  </Tooltip>
                </Box>

                {previewLoading ? (
                  <Box display="flex" justifyContent="center" alignItems="center" p={4}>
                    <CircularProgress />
                    <Typography ml={2}>Generating preview...</Typography>
                  </Box>
                ) : previewResult ? (
                  previewResult.success && previewResult.preview_url ? (
                    <Box>
                      <img
                        src={`${VALIDATION_SERVER_URL}${previewResult.preview_url}`}
                        alt="Asset Preview"
                        style={{
                          maxWidth: '100%',
                          maxHeight: '400px',
                          objectFit: 'contain',
                          border: '1px solid #ddd',
                          borderRadius: '4px'
                        }}
                      />
                      <Box mt={1} display="flex" alignItems="center" gap={1}>
                        <AccessTime fontSize="small" />
                        <Typography variant="caption">
                          Generated in {previewResult.processing_time.toFixed(2)}s
                        </Typography>
                        <Button
                          size="small"
                          startIcon={<Download />}
                          onClick={() => {
                            const link = document.createElement('a');
                            link.href = `${VALIDATION_SERVER_URL}${previewResult.preview_url}`;
                            link.download = `preview_${Date.now()}.png`;
                            link.click();
                          }}
                        >
                          Download
                        </Button>
                      </Box>
                    </Box>
                  ) : (
                    <Alert severity="error">
                      Preview generation failed: {previewResult.error}
                    </Alert>
                  )
                ) : (
                  <Box
                    display="flex"
                    justifyContent="center"
                    alignItems="center"
                    p={4}
                    bgcolor="grey.50"
                    borderRadius={1}
                  >
                    <Typography color="text.secondary">
                      Click a preview button to generate preview
                    </Typography>
                  </Box>
                )}
              </CardContent>
            </Card>
          </Box>
        </Box>
      </DialogContent>

      <DialogActions>
        <Button onClick={onClose}>
          Cancel
        </Button>
        <Button
          variant="contained"
          startIcon={<Send />}
          onClick={handleProceedToBlender}
          disabled={!validationResult?.valid}
          color="primary"
        >
          Send to Blender
        </Button>
      </DialogActions>
    </Dialog>
  );
};

export default ValidationPreviewDialog;