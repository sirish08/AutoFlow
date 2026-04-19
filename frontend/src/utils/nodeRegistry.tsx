import { NodeType, NodeRegistry } from '../types'
import {
  MessageSquare,
  Globe,
  FileText,
  GitBranch,
  Settings,
  Clock,
} from 'lucide-react'

const defaultNodeRegistry: NodeRegistry = {
  llm: {
    type: 'llm',
    category: 'AI',
    label: 'LLM',
    description: 'Call a language model',
    icon: 'MessageSquare',
    color: 'purple',
    defaultConfig: {
      provider: 'openai',
      model: 'gpt-4',
      temperature: 0.7,
      maxTokens: 2000,
    },
    inputSchema: {
      prompt: { type: 'string', description: 'The input prompt' },
    },
    outputSchema: {
      response: { type: 'string', description: 'The model response' },
    },
  },
  http: {
    type: 'http',
    category: 'HTTP',
    label: 'HTTP Request',
    description: 'Make an HTTP request',
    icon: 'Globe',
    color: 'blue',
    defaultConfig: {
      method: 'GET',
      url: '',
      headers: {},
      timeout: 30000,
    },
    inputSchema: {
      url: { type: 'string', description: 'Request URL' },
      method: { type: 'string', description: 'HTTP method' },
    },
    outputSchema: {
      status: { type: 'number', description: 'HTTP status code' },
      data: { type: 'object', description: 'Response body' },
    },
  },
  file_read: {
    type: 'file_read',
    category: 'File',
    label: 'Read File',
    description: 'Read a file from disk',
    icon: 'FileText',
    color: 'green',
    defaultConfig: {
      path: '',
      encoding: 'utf-8',
    },
    inputSchema: {
      path: { type: 'string', description: 'File path' },
    },
    outputSchema: {
      content: { type: 'string', description: 'File content' },
    },
  },
  file_write: {
    type: 'file_write',
    category: 'File',
    label: 'Write File',
    description: 'Write data to a file',
    icon: 'FileText',
    color: 'green',
    defaultConfig: {
      path: '',
      content: '',
      overwrite: true,
    },
    inputSchema: {
      path: { type: 'string', description: 'File path' },
      content: { type: 'string', description: 'Content to write' },
    },
    outputSchema: {
      success: { type: 'boolean', description: 'Write success' },
    },
  },
  conditional: {
    type: 'conditional',
    category: 'Logic',
    label: 'Conditional',
    description: 'Branch based on a condition',
    icon: 'GitBranch',
    color: 'orange',
    defaultConfig: {
      condition: '',
    },
    inputSchema: {
      condition: { type: 'string', description: 'Condition expression' },
    },
    outputSchema: {
      result: { type: 'boolean', description: 'Condition result' },
    },
  },
  script: {
    type: 'script',
    category: 'Utility',
    label: 'Python Script',
    description: 'Execute a Python script',
    icon: 'Settings',
    color: 'gray',
    defaultConfig: {
      code: '# Your code here',
      timeout: 30,
    },
    inputSchema: {
      code: { type: 'string', description: 'Python code' },
    },
    outputSchema: {
      output: { type: 'string', description: 'Script output' },
    },
  },
  delay: {
    type: 'delay',
    category: 'Utility',
    label: 'Delay',
    description: 'Wait for a specified duration',
    icon: 'Clock',
    color: 'gray',
    defaultConfig: {
      seconds: 1,
    },
    inputSchema: {
      seconds: { type: 'number', description: 'Seconds to wait' },
    },
    outputSchema: {
      waited: { type: 'boolean', description: 'Delay completed' },
    },
  },
}

export function getNodeRegistry(): NodeRegistry {
  return defaultNodeRegistry
}

export function getNodeType(type: string): NodeType | undefined {
  return defaultNodeRegistry[type]
}

export function getNodeColor(category: string): string {
  const colors: Record<string, string> = {
    AI: 'from-purple-600 to-purple-700',
    HTTP: 'from-blue-600 to-blue-700',
    File: 'from-green-600 to-green-700',
    Logic: 'from-orange-600 to-orange-700',
    Utility: 'from-slate-600 to-slate-700',
  }
  return colors[category] || 'from-slate-600 to-slate-700'
}

export function getNodeIcon(
  iconName: string
): React.ReactNode {
  const icons: Record<string, React.ReactNode> = {
    MessageSquare: <MessageSquare className="h-5 w-5" />,
    Globe: <Globe className="h-5 w-5" />,
    FileText: <FileText className="h-5 w-5" />,
    GitBranch: <GitBranch className="h-5 w-5" />,
    Settings: <Settings className="h-5 w-5" />,
    Clock: <Clock className="h-5 w-5" />,
  }
  return icons[iconName] || <Settings className="h-5 w-5" />
}

export function getNodesByCategory() {
  const grouped: Record<string, NodeType[]> = {}
  Object.values(defaultNodeRegistry).forEach((node) => {
    if (!grouped[node.category]) {
      grouped[node.category] = []
    }
    grouped[node.category].push(node)
  })
  return grouped
}
