// src/services/mcpBridge.ts
// Simple HTTP bridge to communicate with the MCP server via subprocess
import { spawn, ChildProcess } from 'child_process';

export class MCPBridge {
  private mcpProcess: ChildProcess | null = null;
  private pythonPath: string;
  private serverPath: string;

  constructor(
    pythonPath: string = '"D:/Homefolder/Documents/coding projects/blenderRenderer/.venv/Scripts/python.exe"',
    serverPath: string = 'D:/Homefolder/Documents/coding projects/blenderRenderer/blender-open-mcp'
  ) {
    this.pythonPath = pythonPath;
    this.serverPath = serverPath;
  }

  async startMCPServer(): Promise<void> {
    return new Promise((resolve, reject) => {
      try {
        // Start the MCP server as a subprocess
        this.mcpProcess = spawn(this.pythonPath, [
          '-m', 'blender_open_mcp.server',
          '--ollama-url', 'http://localhost:11434',
          '--ollama-model', 'llama3:latest'
        ], {
          cwd: this.serverPath,
          stdio: ['pipe', 'pipe', 'pipe'],
          shell: true
        });

        this.mcpProcess.stdout?.on('data', (data) => {
          console.log(`MCP Server: ${data.toString()}`);
        });

        this.mcpProcess.stderr?.on('data', (data) => {
          console.error(`MCP Server Error: ${data.toString()}`);
        });

        this.mcpProcess.on('error', (error) => {
          console.error('Failed to start MCP server:', error);
          reject(error);
        });

        // Give the server time to start
        setTimeout(() => {
          if (this.mcpProcess && !this.mcpProcess.killed) {
            resolve();
          } else {
            reject(new Error('MCP server failed to start'));
          }
        }, 3000);

      } catch (error) {
        reject(error);
      }
    });
  }

  async sendMCPMessage(message: any): Promise<any> {
    return new Promise((resolve, reject) => {
      if (!this.mcpProcess || !this.mcpProcess.stdin) {
        reject(new Error('MCP server not running'));
        return;
      }

      let responseData = '';
      
      const onData = (data: Buffer) => {
        responseData += data.toString();
        try {
          const response = JSON.parse(responseData);
          this.mcpProcess?.stdout?.off('data', onData);
          resolve(response);
        } catch {
          // Continue collecting data
        }
      };

      this.mcpProcess.stdout?.on('data', onData);

      // Send the message
      this.mcpProcess.stdin.write(JSON.stringify(message) + '\n');

      // Timeout after 30 seconds
      setTimeout(() => {
        this.mcpProcess?.stdout?.off('data', onData);
        reject(new Error('MCP request timeout'));
      }, 30000);
    });
  }

  stopMCPServer(): void {
    if (this.mcpProcess) {
      this.mcpProcess.kill();
      this.mcpProcess = null;
    }
  }
}

export default MCPBridge;
