import { execFile } from 'node:child_process'
import { promisify } from 'node:util'
import type { GitStatus } from '../../shared/contracts'
const execFileAsync = promisify(execFile)

export async function runGit(root: string, args: string[]): Promise<string> {
  const { stdout } = await execFileAsync('git', args, { cwd: root, windowsHide: true, timeout: 20_000, maxBuffer: 8 * 1024 * 1024 })
  return stdout.trim()
}
export async function gitRoot(path: string): Promise<string> { return runGit(path, ['rev-parse', '--show-toplevel']) }
export async function readGitStatus(root: string): Promise<GitStatus> {
  const [branch, porcelain, counts] = await Promise.all([
    runGit(root, ['branch', '--show-current']).catch(() => 'HEAD'),
    runGit(root, ['status', '--porcelain=v1', '--untracked-files=all']),
    runGit(root, ['rev-list', '--left-right', '--count', '@{upstream}...HEAD']).catch(() => '0\t0')
  ])
  const staged: string[] = []; const unstaged: string[] = []; const untracked: string[] = []
  for (const line of porcelain.split('\n').filter(Boolean)) {
    const code = line.slice(0, 2); const file = line.slice(3)
    if (code === '??') untracked.push(file)
    else { if (code[0] !== ' ') staged.push(file); if (code[1] !== ' ') unstaged.push(file) }
  }
  const [behindRaw, aheadRaw] = counts.split(/\s+/).map(Number)
  return { root, branch: branch || 'HEAD', isClean: porcelain.length === 0, staged, unstaged, untracked, ahead: aheadRaw || 0, behind: behindRaw || 0 }
}
export async function initGitRepo(root: string): Promise<void> { await runGit(root, ['init']) }
