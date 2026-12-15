// Export only the two moving parts. The original combined export remains available.
process.argv.push('--split')
await import('./actors.mjs')
