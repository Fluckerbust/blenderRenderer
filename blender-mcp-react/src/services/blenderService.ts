// src/services/blenderService.ts
import axios from 'axios';

export interface BlenderCommand {
  type: 'prompt' | 'tool' | 'validation';
  data: any;
  timestamp: Date;
}

export interface BlenderResponse {
  success: boolean;
  result: string;
  error?: string;
  timestamp: Date;
  user_approved?: boolean;
  user_feedback?: string;
  validation?: ValidationResult;
}

export interface ValidationResult {
  valid: boolean;
  issues: string[];
  completeness: number;
  object_count: number;
}

export interface AssetValidationResponse {
  success: boolean;
  message: string;
  user_approved?: boolean;
  user_rejected?: boolean;
  user_feedback?: string;
  validation?: ValidationResult;
  feedback?: string;
}

export class BlenderService {
  private bridgeUrl: string = 'http://localhost:5001';
  private ollamaUrl: string = 'http://localhost:11434';
  private model: string = 'llama3:latest';
  private commandHistory: BlenderCommand[] = [];
  private responseHistory: BlenderResponse[] = [];
  private autonomousEnabled: boolean = true;

  constructor() {
    // Initialize service
  }

  async sendPrompt(prompt: string): Promise<BlenderResponse> {
    const command: BlenderCommand = {
      type: 'prompt',
      data: { prompt },
      timestamp: new Date()
    };
    
    this.commandHistory.push(command);

    try {
      // Send prompt to our HTTP bridge
      const response = await axios.post(`${this.bridgeUrl}/api/prompt`, {
        prompt: prompt
      });

      const blenderResponse: BlenderResponse = {
        success: true,
        result: response.data.result || JSON.stringify(response.data, null, 2),
        timestamp: new Date()
      };

      this.responseHistory.push(blenderResponse);
      return blenderResponse;

    } catch (error: any) {
      const errorResponse: BlenderResponse = {
        success: false,
        result: '',
        error: error.message,
        timestamp: new Date()
      };
      
      this.responseHistory.push(errorResponse);
      return errorResponse;
    }
  }

  async executeTool(toolName: string, params: any): Promise<BlenderResponse> {
    const command: BlenderCommand = {
      type: 'tool',
      data: { tool: toolName, params },
      timestamp: new Date()
    };
    
    this.commandHistory.push(command);

    try {
      let result = '';

      switch (toolName) {
        case 'create_object':
          result = await this.createObject(params);
          break;
        case 'modify_object':
          result = await this.modifyObject(params);
          break;
        case 'delete_object':
          result = await this.deleteObject(params);
          break;
        case 'render_image':
          result = await this.renderImage(params);
          break;
        case 'get_scene_info':
          result = await this.getSceneInfo();
          break;
        case 'execute_blender_code':
          result = await this.executeBlenderCode(params);
          break;
        default:
          throw new Error(`Unknown tool: ${toolName}`);
      }

      const response: BlenderResponse = {
        success: true,
        result: result,
        timestamp: new Date()
      };

      this.responseHistory.push(response);
      return response;

    } catch (error: any) {
      const errorResponse: BlenderResponse = {
        success: false,
        result: '',
        error: error.message,
        timestamp: new Date()
      };
      
      this.responseHistory.push(errorResponse);
      return errorResponse;
    }
  }

  // Real implementations using HTTP bridge
  private async createObject(params: any): Promise<string> {
    try {
      const response = await axios.post(`${this.bridgeUrl}/api/blender/create_object`, params);
      return response.data.result || JSON.stringify(response.data, null, 2);
    } catch (error: any) {
      throw new Error(`Failed to create object: ${error.message}`);
    }
  }

  private async modifyObject(params: any): Promise<string> {
    try {
      const response = await axios.post(`${this.bridgeUrl}/api/blender/modify_object`, params);
      return response.data.result || JSON.stringify(response.data, null, 2);
    } catch (error: any) {
      throw new Error(`Failed to modify object: ${error.message}`);
    }
  }

  private async deleteObject(params: any): Promise<string> {
    try {
      const response = await axios.post(`${this.bridgeUrl}/api/blender/delete_object`, params);
      return response.data.result || JSON.stringify(response.data, null, 2);
    } catch (error: any) {
      throw new Error(`Failed to delete object: ${error.message}`);
    }
  }

  private async renderImage(params: any): Promise<string> {
    try {
      const response = await axios.post(`${this.bridgeUrl}/api/blender/render_image`, params);
      return response.data.result || JSON.stringify(response.data, null, 2);
    } catch (error: any) {
      throw new Error(`Failed to render image: ${error.message}`);
    }
  }

  private async getSceneInfo(): Promise<string> {
    try {
      const response = await axios.get(`${this.bridgeUrl}/api/scene`);
      return response.data.result || JSON.stringify(response.data, null, 2);
    } catch (error: any) {
      throw new Error(`Failed to get scene info: ${error.message}`);
    }
  }

  private async executeBlenderCode(params: any): Promise<string> {
    try {
      const response = await axios.post(`${this.bridgeUrl}/api/blender/execute_blender_code`, params);
      return response.data.result || JSON.stringify(response.data, null, 2);
    } catch (error: any) {
      throw new Error(`Failed to execute Blender code: ${error.message}`);
    }
  }

  getCommandHistory(): BlenderCommand[] {
    return [...this.commandHistory];
  }

  getResponseHistory(): BlenderResponse[] {
    return [...this.responseHistory];
  }

  async testOllamaConnection(): Promise<boolean> {
    try {
      const response = await axios.get(`${this.bridgeUrl}/api/health`);
      return response.status === 200 && response.data.ollama_status === 'connected';
    } catch {
      return false;
    }
  }

  async testBlenderConnection(): Promise<boolean> {
    try {
      const response = await axios.get(`${this.bridgeUrl}/api/health`);
      return response.status === 200 && response.data.blender_status === 'connected';
    } catch {
      return false;
    }
  }

  async getOllamaModels(): Promise<string[]> {
    try {
      const response = await axios.get(`${this.bridgeUrl}/api/health`);
      return response.data.available_models || ['llama3:latest'];
    } catch {
      return ['llama3:latest'];
    }
  }

  setModel(model: string): void {
    this.model = model;
  }

  getModel(): string {
    return this.model;
  }

  async createAutonomousAsset(prompt: string, context?: any): Promise<BlenderResponse> {
    const command: BlenderCommand = {
      type: 'tool',
      data: { tool: 'autonomous_asset', prompt, context },
      timestamp: new Date()
    };
    
    this.commandHistory.push(command);

    try {
      const response = await axios.post(`${this.bridgeUrl}/api/autonomous-asset`, {
        prompt: prompt,
        context: context || {}
      });

      const blenderResponse: BlenderResponse = {
        success: response.data.success,
        result: JSON.stringify(response.data.autonomous_result, null, 2),
        timestamp: new Date()
      };

      this.responseHistory.push(blenderResponse);
      return blenderResponse;

    } catch (error: any) {
      const errorResponse: BlenderResponse = {
        success: false,
        result: '',
        error: error.response?.data?.error || error.message,
        timestamp: new Date()
      };
      
      this.responseHistory.push(errorResponse);
      return errorResponse;
    }
  }

  // Validation Methods
  async createWithValidation(assetType: string, params: any = {}): Promise<AssetValidationResponse> {
    const command: BlenderCommand = {
      type: 'validation',
      data: { type: assetType, params },
      timestamp: new Date()
    };
    
    this.commandHistory.push(command);

    try {
      const response = await axios.post(`${this.bridgeUrl}/api/create_with_validation`, {
        type: assetType,
        params: params
      });

      const validationResponse: AssetValidationResponse = {
        success: response.data.success,
        message: response.data.message || `${assetType} validation completed`,
        user_approved: response.data.user_approved,
        user_rejected: response.data.user_rejected,
        user_feedback: response.data.user_feedback,
        validation: response.data.validation,
        feedback: response.data.feedback
      };

      return validationResponse;

    } catch (error: any) {
      return {
        success: false,
        message: error.response?.data?.error || error.message,
        user_rejected: true,
        feedback: error.message
      };
    }
  }

  async validateExistingAsset(assetType: string, assetName: string): Promise<ValidationResult> {
    try {
      const response = await axios.post(`${this.bridgeUrl}/api/validate_asset`, {
        type: assetType,
        name: assetName
      });

      return response.data.validation || {
        valid: false,
        issues: ['Validation failed'],
        completeness: 0,
        object_count: 0
      };

    } catch (error: any) {
      return {
        valid: false,
        issues: [error.response?.data?.error || error.message],
        completeness: 0,
        object_count: 0
      };
    }
  }

  async getAssetVariations(prompt: string): Promise<string[]> {
    try {
      const response = await axios.post(`${this.bridgeUrl}/api/asset-variations`, {
        prompt: prompt
      });

      if (response.data.success) {
        return response.data.variations || [];
      }
      return [];

    } catch (error) {
      console.error('Failed to get asset variations:', error);
      return [];
    }
  }

  async getToolRegistry(): Promise<any> {
    try {
      const response = await axios.get(`${this.bridgeUrl}/api/tool-registry`);
      
      if (response.data.success) {
        return {
          registry: response.data.registry,
          toolCount: response.data.tool_count
        };
      }
      return { registry: {}, toolCount: 0 };

    } catch (error) {
      console.error('Failed to get tool registry:', error);
      return { registry: {}, toolCount: 0 };
    }
  }

  setAutonomousEnabled(enabled: boolean): void {
    this.autonomousEnabled = enabled;
  }

  isAutonomousEnabled(): boolean {
    return this.autonomousEnabled;
  }
}

export default BlenderService;
