# GitHub Repository Operations

## Repositório oficial

O repositório já existe em [Napse-Digital/napse-digital-desktop](https://github.com/Napse-Digital/napse-digital-desktop) e é privado. Use main como branch de integração e abra branches de trabalho/PRs para mudanças maiores. Não crie um segundo repositório para este produto.

## Gerenciador de pacotes

Este repositório usa pnpm 12.24.0, definido no campo packageManager de package.json. Use Node.js 22.13+ (Node 24 recomendado) e execute:

    corepack enable pnpm
    pnpm --version
    pnpm install

Não adicione package-lock.json, yarn.lock ou use npm para instalar dependências. O único lockfile aceito é pnpm-lock.yaml.

## Lockfile e CI

Se pnpm-lock.yaml não existir, a CI executa o bootstrap com pnpm install --no-frozen-lockfile. Após typecheck, testes e build passarem no push de main, o workflow comita o lockfile automaticamente uma única vez. Todas as execuções seguintes usam pnpm install --frozen-lockfile. O commit automático fica limitado ao lockfile gerado e não faz outras alterações.

## Releases

Após CI verde e revisão humana, crie uma tag semver (v0.1.0, por exemplo). A workflow Desktop Release empacota Windows, macOS e Linux e publica os instaladores no GitHub Release. Não crie tags de release antes de validar typecheck, testes e builds de cada plataforma.
