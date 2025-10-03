// src/services/mcpClient.ts
import axios from 'axios';

export interface MCPRequest {
  jsonrpc: '2.0';
  id: string | number;
  method: string;
  params?: any;
}

export interface MCPResponse {
  jsonrpc: '2.0';
  id: string | number;
  result?: any;
  error?: {
    code: number;
    message: string;
    data?: any;
  };
}

export interface BlenderTool {
  name: string;
  description: string;
  parameters: any;
}

export class MCPClient {
  private baseUrl: string;
  private requestId: number = 1;

  constructor(baseUrl: string = 'http://localhost:8000') {
    this.baseUrl = baseUrl;
  }

  private generateId(): number {
    return this.requestId++;
  }

  // Since MCP typically uses stdio, we'll create a simple HTTP proxy approach
  // This assumes you have a simple HTTP wrapper around the MCP server
  async sendPrompt(prompt: string): Promise<string> {
    try {
      const response = await axios.post(`${this.baseUrl}/prompt`, {
        prompt: prompt,
        model: 'llama3:latest'
      }, {
        headers: {
          'Content-Type': 'application/json',
        },
        timeout: 30000
      });
      
      return response.data.response || response.data.result || 'No response';
    } catch (error: any) {
      console.error('Error sending prompt:', error);
      throw new Error(`Failed to send prompt: ${error.message}`);
    }
  }

  // Tool-specific methods for direct Blender control
  async getSceneInfo(): Promise<any> {
    try {
      const response = await axios.post(`${this.baseUrl}/tool`, {
        tool: 'get_scene_info',
        params: {}
      });
      return JSON.parse(response.data.result || '{}');
    } catch (error: any) {
      console.error('Error getting scene info:', error);
      throw new Error(`Failed to get scene info: ${error.message}`);
    }
  }

  async createObject(type: string = 'CUBE', name?: string, location?: number[], rotation?: number[], scale?: number[]): Promise<string> {
    try {
      const response = await axios.post(`${this.baseUrl}/tool`, {
        tool: 'create_object',
        params: {
          type,
          name,
          location,
          rotation,
          scale
        }
      });
      return response.data.result || 'Object created';
    } catch (error: any) {
      console.error('Error creating object:', error);
      throw new Error(`Failed to create object: ${error.message}`);
    }
  }

  async modifyObject(name: string, location?: number[], rotation?: number[], scale?: number[], visible?: boolean): Promise<string> {
    try {
      const response = await axios.post(`${this.baseUrl}/tool`, {
        tool: 'modify_object',
        params: {
          name,
          location,
          rotation,
          scale,
          visible
        }
      });
      return response.data.result || 'Object modified';
    } catch (error: any) {
      console.error('Error modifying object:', error);
      throw new Error(`Failed to modify object: ${error.message}`);
    }
  }

  async deleteObject(name: string): Promise<string> {
    try {
      const response = await axios.post(`${this.baseUrl}/tool`, {
        tool: 'delete_object',
        params: { name }
      });
      return response.data.result || 'Object deleted';
    } catch (error: any) {
      console.error('Error deleting object:', error);
      throw new Error(`Failed to delete object: ${error.message}`);
    }
  }

  async renderImage(filePath: string = 'render.png'): Promise<string> {
    try {
      const response = await axios.post(`${this.baseUrl}/tool`, {
        tool: 'render_image',
        params: { file_path: filePath }
      });
      return response.data.result || 'Image rendered';
    } catch (error: any) {
      console.error('Error rendering image:', error);
      throw new Error(`Failed to render image: ${error.message}`);
    }
  }

  async executeBlenderCode(code: string): Promise<string> {
    try {
      const response = await axios.post(`${this.baseUrl}/tool`, {
        tool: 'execute_blender_code',
        params: { code }
      });
      return response.data.result || 'Code executed';
    } catch (error: any) {
      console.error('Error executing code:', error);
      throw new Error(`Failed to execute code: ${error.message}`);
    }
  }

  async getOllamaModels(): Promise<string[]> {
    try {
      const response = await axios.post(`${this.baseUrl}/tool`, {
        tool: 'get_ollama_models',
        params: {}
      });
      const result = response.data.result || '';
      // Parse the model list from the response
      const lines = result.split('\n').filter((line: string) => line.trim() && !line.includes('Available Ollama models:'));
      return lines.map((line: string) => line.trim());
    } catch (error: any) {
      console.error('Error getting Ollama models:', error);
      throw new Error(`Failed to get Ollama models: ${error.message}`);
    }
  }

  async setOllamaModel(modelName: string): Promise<string> {
    try {
      const response = await axios.post(`${this.baseUrl}/tool`, {
        tool: 'set_ollama_model',
        params: { model_name: modelName }
      });
      return response.data.result || 'Model set';
    } catch (error: any) {
      console.error('Error setting Ollama model:', error);
      throw new Error(`Failed to set Ollama model: ${error.message}`);
    }
  }
}

export default MCPClient;
