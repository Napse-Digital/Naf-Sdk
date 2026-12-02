import { app, dialog } from 'electron'
import { access, mkdir, writeFile } from 'node:fs/promises'
import { join, basename } from 'node:path'
import type { WorkspaceInfo } from '../../shared/contracts'
import { getWorkspace, setWorkspace } from './settings'
import { gitRoot, initGitRepo } from './git'

async function exists(path: string): Promise<boolean> { try { await access(path); return true } catch { return false } }
export async function selectWorkspace(): Promise<WorkspaceInfo | null> {
  const result = await dialog.showOpenDialog({ title: 'Selecionar repositório Git da Napse', properties: ['openDirectory', 'createDirectory'] })
  if (result.canceled || !result.filePaths[0]) return null
  const selected = result.filePaths[0]
  let root: string
  try { root = await gitRoot(selected) } catch { throw new Error('A pasta selecionada não é um repositório Git. Inicialize o Git nela ou selecione um repositório existente.') }
  const info: WorkspaceInfo = { path: root, name: basename(root), napseInitialized: await exists(join(root, '.napse', 'organization.yaml')) }
  await setWorkspace(info)
  return info
}
export async function initializeWorkspace(): Promise<WorkspaceInfo | null> {
  const result = await dialog.showOpenDialog({ title: 'Escolher ou criar pasta do repositório Napse', properties: ['openDirectory', 'createDirectory'] })
  if (result.canceled || !result.filePaths[0]) return null
  let root = result.filePaths[0]
  try { root = await gitRoot(root) } catch { await initGitRepo(root) }
  const napseDir = join(root, '.napse')
  await mkdir(join(napseDir, 'tasks'), { recursive: true })
  await mkdir(join(napseDir, 'projects'), { recursive: true })
  await mkdir(join(napseDir, 'missions'), { recursive: true })
  await mkdir(join(napseDir, 'decisions'), { recursive: true })
  await mkdir(join(napseDir, 'policies'), { recursive: true })
  await mkdir(join(napseDir, 'events'), { recursive: true })
  const organizationFile = join(napseDir, 'organization.yaml')
  if (!await exists(organizationFile)) await writeFile(organizationFile, 'id: napse\nname: Napse\nrepresentation: Napse Digital\nschema_version: 1\ncreated_at: "' + new Date().toISOString() + '"\n', 'utf8')
  const readme = join(napseDir, 'README.md')
  if (!await exists(readme)) await writeFile(readme, '# Napse workspace\n\nEste diretório contém registros canônicos versionados da Napse. Não armazene secrets, tokens ou dados pessoais não autorizados.\n', 'utf8')
  const info: WorkspaceInfo = { path: root, name: basename(root), napseInitialized: true }
  await setWorkspace(info)
  return info
}
export async function currentWorkspace(): Promise<WorkspaceInfo | null> {
  const current = await getWorkspace()
  if (!current) return null
  const napseInitialized = await exists(join(current.path, '.napse', 'organization.yaml'))
  if (napseInitialized !== current.napseInitialized) { const refreshed = { ...current, napseInitialized }; await setWorkspace(refreshed); return refreshed }
  return current
}
