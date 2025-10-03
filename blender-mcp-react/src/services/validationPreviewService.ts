import axios, { AxiosResponse } from 'axios';

// API Configuration
const VALIDATION_SERVER_URL = process.env.REACT_APP_VALIDATION_URL || 'http://localhost:9877';
const PREVIEW_SERVER_URL = process.env.REACT_APP_PREVIEW_URL || 'http://localhost:9878';
const BLENDER_SOCKET_URL = process.env.REACT_APP_BLENDER_URL || 'http://localhost:9876';

// Type definitions
export interface AssetData {
  type: string;
  vertices?: number[][];
  faces?: number[][];
  name?: string;
  [key: string]: any;
}

export interface ValidationResult {
  valid: boolean;
  errors: string[];
  warnings: string[];
  metrics: Record<string, any>;
  preview_url?: string;
  processing_time: number;
}

export interface ValidationRequest {
  asset_data: AssetData;
  validation_rules?: Record<string, any>;
  generate_preview?: boolean;
}

export interface PreviewResult {
  success: boolean;
  preview_url?: string;
  error?: string;
  processing_time: number;
}

export interface PreviewRequest {
  asset_data: AssetData;
  preview_settings?: {
    width?: number;
    height?: number;
    quality?: 'low' | 'medium' | 'high';
    samples?: number;
    engine?: 'EEVEE' | 'CYCLES';
  };
}

export interface ServerHealth {
  status: string;
  service: string;
  [key: string]: any;
}

export interface ValidationStats {
  total_validations: number;
  successful_validations: number;
  success_rate: number;
  cache_size: number;
  mesh_processing_available: boolean;
}

class ValidationPreviewService {
  private validationBaseUrl: string;
  private previewBaseUrl: string;
  private blenderBaseUrl: string;

  constructor() {
    this.validationBaseUrl = VALIDATION_SERVER_URL;
    this.previewBaseUrl = PREVIEW_SERVER_URL;
    this.blenderBaseUrl = BLENDER_SOCKET_URL;
  }

  // Validation API Methods
  async validateAsset(request: ValidationRequest): Promise<ValidationResult> {
    try {
      const response: AxiosResponse<ValidationResult> = await axios.post(
        `${this.validationBaseUrl}/validate/asset`,
        request,
        {
          timeout: 30000,
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Validation failed: ${error.message}`);
    }
  }

  async validateFile(file: File): Promise<ValidationResult> {
    try {
      const formData = new FormData();
      formData.append('file', file);

      const response: AxiosResponse<ValidationResult> = await axios.post(
        `${this.validationBaseUrl}/validate/file`,
        formData,
        {
          timeout: 60000,
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`File validation failed: ${error.message}`);
    }
  }

  async getValidationHealth(): Promise<ServerHealth> {
    try {
      const response: AxiosResponse<ServerHealth> = await axios.get(
        `${this.validationBaseUrl}/health`,
        { timeout: 5000 }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Validation server health check failed: ${error.message}`);
    }
  }

  async getValidationStats(): Promise<ValidationStats> {
    try {
      const response: AxiosResponse<ValidationStats> = await axios.get(
        `${this.validationBaseUrl}/validation/stats`,
        { timeout: 5000 }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Failed to get validation stats: ${error.message}`);
    }
  }

  async clearValidationCache(): Promise<{ message: string }> {
    try {
      const response = await axios.delete(
        `${this.validationBaseUrl}/validation/cache`,
        { timeout: 5000 }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Failed to clear validation cache: ${error.message}`);
    }
  }

  // Preview API Methods
  async generatePreview(request: PreviewRequest): Promise<PreviewResult> {
    try {
      const response: AxiosResponse<PreviewResult> = await axios.post(
        `${this.previewBaseUrl}/generate/preview`,
        request,
        {
          timeout: 120000, // 2 minutes for preview generation
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Preview generation failed: ${error.message}`);
    }
  }

  async generateQuickPreview(request: PreviewRequest): Promise<PreviewResult> {
    try {
      const response: AxiosResponse<PreviewResult> = await axios.post(
        `${this.previewBaseUrl}/preview/quick`,
        request,
        {
          timeout: 30000, // 30 seconds for quick preview
          headers: {
            'Content-Type': 'application/json',
          },
        }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Quick preview generation failed: ${error.message}`);
    }
  }

  async getPreviewHealth(): Promise<ServerHealth> {
    try {
      const response: AxiosResponse<ServerHealth> = await axios.get(
        `${this.previewBaseUrl}/health`,
        { timeout: 5000 }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Preview server health check failed: ${error.message}`);
    }
  }

  async getJobStatus(jobId: string): Promise<any> {
    try {
      const response = await axios.get(
        `${this.previewBaseUrl}/jobs/${jobId}`,
        { timeout: 5000 }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Failed to get job status: ${error.message}`);
    }
  }

  async listJobs(): Promise<any> {
    try {
      const response = await axios.get(
        `${this.previewBaseUrl}/jobs`,
        { timeout: 5000 }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Failed to list jobs: ${error.message}`);
    }
  }

  async cancelJob(jobId: string): Promise<{ message: string }> {
    try {
      const response = await axios.delete(
        `${this.previewBaseUrl}/jobs/${jobId}`,
        { timeout: 5000 }
      );
      return response.data;
    } catch (error: any) {
      throw new Error(`Failed to cancel job: ${error.message}`);
    }
  }

  // Utility Methods
  getPreviewImageUrl(previewUrl: string): string {
    if (previewUrl.startsWith('http')) {
      return previewUrl;
    }
    return `${this.previewBaseUrl}${previewUrl}`;
  }

  async downloadPreview(previewUrl: string, filename?: string): Promise<void> {
    try {
      const fullUrl = this.getPreviewImageUrl(previewUrl);
      const response = await axios.get(fullUrl, {
        responseType: 'blob',
        timeout: 30000,
      });

      const blob = new Blob([response.data], { type: 'image/png' });
      const url = window.URL.createObjectURL(blob);
      
      const link = document.createElement('a');
      link.href = url;
      link.download = filename || `preview_${Date.now()}.png`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      
      window.URL.revokeObjectURL(url);
    } catch (error: any) {
      throw new Error(`Failed to download preview: ${error.message}`);
    }
  }

  // Health check for all services
  async checkAllServices(): Promise<{
    validation: { healthy: boolean; data?: ServerHealth; error?: string };
    preview: { healthy: boolean; data?: ServerHealth; error?: string };
  }> {
    const results = {
      validation: { healthy: false } as any,
      preview: { healthy: false } as any,
    };

    // Check validation server
    try {
      const validationHealth = await this.getValidationHealth();
      results.validation = {
        healthy: validationHealth.status === 'healthy',
        data: validationHealth,
      };
    } catch (error: any) {
      results.validation = {
        healthy: false,
        error: error.message,
      };
    }

    // Check preview server
    try {
      const previewHealth = await this.getPreviewHealth();
      results.preview = {
        healthy: previewHealth.status === 'healthy',
        data: previewHealth,
      };
    } catch (error: any) {
      results.preview = {
        healthy: false,
        error: error.message,
      };
    }

    return results;
  }

  // Create asset data from mesh information
  createMeshAssetData(
    vertices: number[][],
    faces: number[][],
    name?: string
  ): AssetData {
    return {
      type: 'mesh',
      name: name || `mesh_${Date.now()}`,
      vertices,
      faces,
    };
  }

  // Create asset data from scene information
  createSceneAssetData(objects: any[], name?: string): AssetData {
    return {
      type: 'scene',
      name: name || `scene_${Date.now()}`,
      objects,
    };
  }

  // Validate before sending to Blender
  async validateAndPreview(
    assetData: AssetData,
    generatePreview: boolean = true
  ): Promise<{
    validation: ValidationResult;
    preview?: PreviewResult;
  }> {
    // First validate
    const validation = await this.validateAsset({
      asset_data: assetData,
      generate_preview: false,
    });

    const result: any = { validation };

    // Generate preview if validation passed and requested
    if (validation.valid && generatePreview) {
      try {
        const preview = await this.generateQuickPreview({
          asset_data: assetData,
          preview_settings: {
            quality: 'medium',
            width: 512,
            height: 512,
          },
        });
        result.preview = preview;
      } catch (error) {
        console.warn('Preview generation failed:', error);
        // Don't fail the whole operation if preview fails
      }
    }

    return result;
  }
}

// Create and export service instance
export const validationPreviewService = new ValidationPreviewService();

// Export the service class for testing or custom instances
export { ValidationPreviewService };

export default validationPreviewService;