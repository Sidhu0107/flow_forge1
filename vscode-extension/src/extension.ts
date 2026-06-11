/* FlowForge VS Code Extension */

import * as vscode from "vscode"


export function activate(context: vscode.ExtensionContext) {
  // Register commands
  const commands = [
    vscode.commands.registerCommand("flowforge.startPipeline", () => {}),
    vscode.commands.registerCommand("flowforge.startPipelineFromFile", () => {}),
    vscode.commands.registerCommand("flowforge.viewPipelines", () => {}),
    vscode.commands.registerCommand("flowforge.approveStage", () => {}),
    vscode.commands.registerCommand("flowforge.rejectStage", () => {}),
    vscode.commands.registerCommand("flowforge.connectLive", (id: string) => {}),
    vscode.commands.registerCommand("flowforge.refreshPipelines", () => {}),
  ]

  context.subscriptions.push(...commands)
}


export function deactivate() {}