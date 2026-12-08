import { contextBridge, ipcRenderer } from 'electron'
import { IPC } from '../shared/ipc-channels'
import type { NapseBridge } from '../shared/contracts'

const bridge: NapseBridge = {
  app: { version: () => ipcRenderer.invoke(IPC.appVersion) },
  workspace: {
    select: () => ipcRenderer.invoke(IPC.workspaceSelect),
    initialize: () => ipcRenderer.invoke(IPC.workspaceInitialize),
    current: () => ipcRenderer.invoke(IPC.workspaceCurrent)
  },
  git: { status: () => ipcRenderer.invoke(IPC.gitStatus) },
  tasks: {
    list: () => ipcRenderer.invoke(IPC.tasksList),
    create: (input) => ipcRenderer.invoke(IPC.tasksCreate, input),
    updateStatus: (input) => ipcRenderer.invoke(IPC.tasksUpdateStatus, input)
  },
  github: {
    status: () => ipcRenderer.invoke(IPC.githubStatus),
    configure: (input) => ipcRenderer.invoke(IPC.githubConfigure, input),
    startDeviceFlow: () => ipcRenderer.invoke(IPC.githubStartDeviceFlow),
    pollDeviceFlow: () => ipcRenderer.invoke(IPC.githubPollDeviceFlow),
    disconnect: () => ipcRenderer.invoke(IPC.githubDisconnect),
    repositories: () => ipcRenderer.invoke(IPC.githubRepositories)
  },
  intake: { preview: (input) => ipcRenderer.invoke(IPC.intakePreview, input) },
  providers: {
    list: () => ipcRenderer.invoke(IPC.providersList),
    save: (input) => ipcRenderer.invoke(IPC.providersSave, input),
    test: (id) => ipcRenderer.invoke(IPC.providersTest, id)
  },
  shell: { openExternal: (url) => ipcRenderer.invoke(IPC.shellOpenExternal, url) }
}
contextBridge.exposeInMainWorld('napse', bridge)
