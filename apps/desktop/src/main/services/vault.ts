import { app, safeStorage } from 'electron'
import { mkdir, readFile, writeFile, rename } from 'node:fs/promises'
import { randomUUID } from 'node:crypto'
import { dirname, join } from 'node:path'

type VaultData = Record<string, string>
const vaultPath = () => join(app.getPath('userData'), 'vault.enc.json')
async function readVault(): Promise<VaultData> {
  try { return JSON.parse(await readFile(vaultPath(), 'utf8')) as VaultData }
  catch (error) { if ((error as NodeJS.ErrnoException).code === 'ENOENT') return {}; throw new Error('O cofre local está corrompido ou ilegível; nenhum segredo foi sobrescrito. Faça backup do arquivo vault.enc.json e recupere-o antes de continuar.') }
}
async function assertSecureVault(): Promise<void> {
  if (!await safeStorage.isAsyncEncryptionAvailable()) throw new Error('O armazenamento criptografado do sistema operacional não está disponível.')
  if (process.platform === 'linux' && safeStorage.getSelectedStorageBackend() === 'basic_text') throw new Error('O ambiente Linux não possui um cofre seguro detectado (basic_text). Configure GNOME Keyring ou KWallet antes de guardar credenciais.')
}
async function writeVault(data: VaultData): Promise<void> {
  await assertSecureVault()
  const path = vaultPath(); await mkdir(dirname(path), { recursive: true }); const temp = `${path}.${randomUUID()}.tmp`
  await writeFile(temp, JSON.stringify(data, null, 2), { encoding: 'utf8', flag: 'wx' }); await rename(temp, path)
}
export async function encryptSecret(key: string, value: string): Promise<void> {
  await assertSecureVault()
  const vault = await readVault()
  vault[key] = (await safeStorage.encryptStringAsync(value)).toString('base64')
  await writeVault(vault)
}
export async function getSecret(key: string): Promise<string | undefined> {
  const vault = await readVault(); const encrypted = vault[key]
  if (!encrypted) return undefined
  await assertSecureVault()
  let decrypted = await safeStorage.decryptStringAsync(Buffer.from(encrypted, 'base64'))
  if (decrypted.shouldReEncrypt) decrypted = await safeStorage.decryptStringAsync(Buffer.from(encrypted, 'base64'))
  return decrypted.result
}
export async function removeSecret(key: string): Promise<void> { const vault = await readVault(); delete vault[key]; await writeVault(vault) }
