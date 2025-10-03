import React, { useState, useEffect } from 'react';
import {
  Box,
  Paper,
  Typography,
  Tab,
  Tabs,
  FormControlLabel,
  Checkbox,
  Button,
  Chip,
  Grid,
  Card,
  CardContent,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  TextField,
  Divider,
  IconButton,
  Tooltip
} from '@mui/material';
import type { GridProps } from '@mui/material/Grid';
import {
  Refresh as RefreshIcon,
  Clear as ClearIcon,
  FilterList as FilterIcon,
  Compare as CompareIcon,
  Download as DownloadIcon
} from '@mui/icons-material';
import axios from 'axios';

interface LogEntry {
  id: number;
  timestamp: string;
  component: string;
  level: string;
  message: string;
  data?: any;
}

interface LogViewerProps {
  bridgeUrl: string;
}

const LogViewer: React.FC<LogViewerProps> = ({ bridgeUrl }) => {
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [filteredLogs, setFilteredLogs] = useState<LogEntry[]>([]);
  const [selectedTab, setSelectedTab] = useState(0);
  const [componentFilter, setComponentFilter] = useState<string>('');
  const [levelFilter, setLevelFilter] = useState<string>('');
  const [selectedLogs, setSelectedLogs] = useState<Set<number>>(new Set());
  const [compareMode, setCompareMode] = useState(false);
  const [autoRefresh, setAutoRefresh] = useState(false);
  const [components, setComponents] = useState<string[]>([]);
  const [levels, setLevels] = useState<string[]>([]);
  const [searchTerm, setSearchTerm] = useState('');

  // Auto-refresh effect
  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (autoRefresh) {
      interval = setInterval(fetchLogs, 2000); // Refresh every 2 seconds
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [autoRefresh]);

  const fetchLogs = async () => {
    try {
      const response = await axios.get(`${bridgeUrl}/api/logs?limit=200`);
      const data = response.data;
      
      setLogs(data.logs);
      setComponents(data.components || []);
      setLevels(data.levels || []);
      
      // Apply filters
      applyFilters(data.logs);
    } catch (error) {
      console.error('Error fetching logs:', error);
    }
  };

  const applyFilters = (logData: LogEntry[] = logs) => {
    let filtered = logData;

    if (componentFilter) {
      filtered = filtered.filter(log => log.component === componentFilter);
    }

    if (levelFilter) {
      filtered = filtered.filter(log => log.level === levelFilter);
    }

    if (searchTerm) {
      filtered = filtered.filter(log => 
        log.message.toLowerCase().includes(searchTerm.toLowerCase()) ||
        log.component.toLowerCase().includes(searchTerm.toLowerCase())
      );
    }

    setFilteredLogs(filtered);
  };

  // Apply filters when dependencies change
  useEffect(() => {
    applyFilters();
  }, [componentFilter, levelFilter, searchTerm, logs]);

  const clearLogs = async () => {
    try {
      await axios.post(`${bridgeUrl}/api/logs/clear`);
      setLogs([]);
      setFilteredLogs([]);
      setSelectedLogs(new Set());
    } catch (error) {
      console.error('Error clearing logs:', error);
    }
  };

  const toggleLogSelection = (logId: number) => {
    const newSelected = new Set(selectedLogs);
    if (newSelected.has(logId)) {
      newSelected.delete(logId);
    } else {
      newSelected.add(logId);
    }
    setSelectedLogs(newSelected);
  };

  const exportLogs = () => {
    const exportData = compareMode 
      ? filteredLogs.filter(log => selectedLogs.has(log.id))
      : filteredLogs;
    
    const dataStr = JSON.stringify(exportData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `blender_logs_${new Date().toISOString().slice(0, 19)}.json`;
    link.click();
    URL.revokeObjectURL(url);
  };

  const getLevelColor = (level: string) => {
    switch (level) {
      case 'ERROR': return 'error';
      case 'SUCCESS': return 'success';
      case 'INFO': return 'info';
      case 'WARNING': return 'warning';
      default: return 'default';
    }
  };

  const getComponentColor = (component: string) => {
    switch (component) {
      case 'HTTP_BRIDGE': return '#2196f3';
      case 'BLENDER_CLIENT': return '#4caf50';
      case 'REACT_FRONTEND': return '#ff9800';
      case 'BLENDER_MCP': return '#9c27b0';
      default: return '#757575';
    }
  };

  const formatTimestamp = (timestamp: string) => {
    return new Date(timestamp).toLocaleTimeString();
  };

  const renderLogEntry = (log: LogEntry, isSelected: boolean = false) => (
    <Card 
      key={log.id}
      sx={{ 
        mb: 1, 
        border: isSelected ? '2px solid #2196f3' : '1px solid #e0e0e0',
        backgroundColor: isSelected ? '#f3f8ff' : 'white'
      }}
    >
      <CardContent sx={{ p: 2, '&:last-child': { pb: 2 } }}>
        <Box display="flex" alignItems="center" justifyContent="space-between" mb={1}>
          <Box display="flex" alignItems="center" gap={1}>
            {compareMode && (
              <Checkbox
                checked={selectedLogs.has(log.id)}
                onChange={() => toggleLogSelection(log.id)}
                size="small"
              />
            )}
            <Chip
              label={log.component}
              size="small"
              sx={{ 
                backgroundColor: getComponentColor(log.component),
                color: 'white',
                fontWeight: 'bold'
              }}
            />
            <Chip
              label={log.level}
              size="small"
              color={getLevelColor(log.level) as any}
            />
            <Typography variant="caption" color="textSecondary">
              {formatTimestamp(log.timestamp)}
            </Typography>
          </Box>
          <Typography variant="caption" color="textSecondary">
            #{log.id}
          </Typography>
        </Box>
        
        <Typography variant="body2" sx={{ mb: 1 }}>
          {log.message}
        </Typography>
        
        {log.data && (
          <Box sx={{ mt: 1 }}>
            <Typography variant="caption" color="textSecondary">
              Data:
            </Typography>
            <Box 
              component="pre" 
              sx={{ 
                fontSize: '0.75rem',
                backgroundColor: '#f5f5f5',
                p: 1,
                borderRadius: 1,
                maxHeight: '100px',
                overflow: 'auto',
                whiteSpace: 'pre-wrap'
              }}
            >
              {JSON.stringify(log.data, null, 2)}
            </Box>
          </Box>
        )}
      </CardContent>
    </Card>
  );

  // Fetch logs on component mount
  useEffect(() => {
    fetchLogs();
  }, []);

  return (
    <Box>
      <Paper sx={{ p: 2, mb: 2 }}>
        <Box display="flex" alignItems="center" justifyContent="between" mb={2}>
          <Typography variant="h6">System Logs</Typography>
          <Box display="flex" gap={1}>
            <FormControlLabel
              control={
                <Checkbox
                  checked={autoRefresh}
                  onChange={(e) => setAutoRefresh(e.target.checked)}
                />
              }
              label="Auto Refresh"
            />
            <Tooltip title="Refresh Logs">
              <IconButton onClick={fetchLogs}>
                <RefreshIcon />
              </IconButton>
            </Tooltip>
            <Tooltip title="Clear All Logs">
              <IconButton onClick={clearLogs} color="error">
                <ClearIcon />
              </IconButton>
            </Tooltip>
            <Tooltip title="Toggle Compare Mode">
              <IconButton 
                onClick={() => setCompareMode(!compareMode)}
                color={compareMode ? "primary" : "default"}
              >
                <CompareIcon />
              </IconButton>
            </Tooltip>
            <Tooltip title="Export Logs">
              <IconButton onClick={exportLogs}>
                <DownloadIcon />
              </IconButton>
            </Tooltip>
          </Box>
        </Box>

        <Box display="flex" flexWrap="wrap" gap={2} mb={2}>
          <Box flexGrow={1} minWidth="200px">
            <TextField
              fullWidth
              size="small"
              label="Search"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search logs..."
            />
          </Box>
          <Box minWidth="150px">
            <FormControl fullWidth size="small">
              <InputLabel>Component</InputLabel>
              <Select
                value={componentFilter}
                onChange={(e) => setComponentFilter(e.target.value)}
                label="Component"
              >
                <MenuItem value="">All Components</MenuItem>
                {components.map(component => (
                  <MenuItem key={component} value={component}>
                    {component}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Box>
          <Box minWidth="120px">
            <FormControl fullWidth size="small">
              <InputLabel>Level</InputLabel>
              <Select
                value={levelFilter}
                onChange={(e) => setLevelFilter(e.target.value)}
                label="Level"
              >
                <MenuItem value="">All Levels</MenuItem>
                {levels.map(level => (
                  <MenuItem key={level} value={level}>
                    {level}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Box>
          <Box display="flex" alignItems="center" gap={1}>
            <Typography variant="body2">
              {filteredLogs.length} / {logs.length} logs
            </Typography>
            {compareMode && (
              <Typography variant="body2" color="primary">
                ({selectedLogs.size} selected)
              </Typography>
            )}
          </Box>
        </Box>
      </Paper>

      <Tabs 
        value={selectedTab} 
        onChange={(_, newValue) => setSelectedTab(newValue)}
        sx={{ borderBottom: 1, borderColor: 'divider', mb: 2 }}
      >
        <Tab label="All Logs" />
        <Tab label="Side by Side Compare" disabled={!compareMode || selectedLogs.size < 2} />
      </Tabs>

      {selectedTab === 0 && (
        <Box>
          {filteredLogs.length === 0 ? (
            <Paper sx={{ p: 4, textAlign: 'center' }}>
              <Typography variant="body1" color="textSecondary">
                No logs found. Try adjusting your filters or refresh the logs.
              </Typography>
            </Paper>
          ) : (
            <Box>
              {filteredLogs.map(log => renderLogEntry(log, selectedLogs.has(log.id)))}
            </Box>
          )}
        </Box>
      )}

      {selectedTab === 1 && compareMode && (
        <Box display="flex" flexWrap="wrap" gap={2}>
          {Array.from(selectedLogs).slice(0, 4).map((logId, index) => {
            const log = logs.find(l => l.id === logId);
            if (!log) return null;
            
            return (
              <Box key={logId} flexBasis="48%" minWidth="300px">
                <Typography variant="h6" gutterBottom>
                  Comparison {index + 1}
                </Typography>
                {renderLogEntry(log, true)}
              </Box>
            );
          })}
        </Box>
      )}
    </Box>
  );
};

export default LogViewer;
