#!/usr/bin/env node
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { execSync } from 'child_process';
import yaml from 'js-yaml';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname, '..');
const SKILLS_DIR = path.join(ROOT_DIR, 'skills');
const SCRIPTS_DIR = path.join(ROOT_DIR, 'scripts');
const MANIFEST_PATH = process.env.AGENT_SKILLS_MANIFEST || path.join(ROOT_DIR, 'manifest.yaml');
const HOME_DIR = process.env.HOME;
const REFERENCES_DIR = path.join(ROOT_DIR, 'references');
const REFERENCES_LINK = path.join(HOME_DIR, '.agents', 'references');
const DESIGN_CONTRACT = 'cross-media-design.md';
// Single runtime: the generic Agents directory. The Claude Code runtime was
// retired on 2026-11-19; links previously created there are pruned on install
// so the two runtimes cannot drift again.
const RUNTIME_DIRS = [path.join(HOME_DIR, '.agents', 'skills')];

// Retired runtimes: existing links that point into this repo are removed.
const DEPRECATED_RUNTIME_DIRS = [path.join(HOME_DIR, '.claude', 'skills')];

function loadManifest() {
  const manifest = yaml.load(fs.readFileSync(MANIFEST_PATH, 'utf8'));
  if (!Array.isArray(manifest?.skills) || !manifest.skills.length) {
    throw new Error('Missing or empty skills registry');
  }
  const names = new Set();
  for (const { name, enabled } of manifest.skills) {
    if (typeof name !== 'string' || !/^[a-zA-Z0-9][a-zA-Z0-9._-]*$/.test(name)
        || names.has(name) || (enabled !== undefined && typeof enabled !== 'boolean')) {
      throw new Error('Invalid or duplicate skill entry: ' + name);
    }
    names.add(name);
  }
  return manifest;
}

function getEnabledSkills(manifest) {
  if (!manifest || !manifest.skills) return [];
  return manifest.skills.filter(s => s.enabled !== false);
}

// Inspect the immediate target, including dangling and relative links.
// Never follow an external symlink chain to infer ownership.
function linkTarget(file) {
  const stat = fs.lstatSync(file, { throwIfNoEntry: false });
  if (!stat) return undefined;
  if (!stat.isSymbolicLink()) return null;
  return path.resolve(path.dirname(file), fs.readlinkSync(file));
}

function owned(name, target) {
  if (name === '.scripts') return target === SCRIPTS_DIR;
  return Boolean(target) && path.dirname(target) === SKILLS_DIR;
}

function expectedLinks(manifest) {
  const links = new Map([['.scripts', SCRIPTS_DIR]]);
  for (const { name } of getEnabledSkills(manifest)) {
    links.set(name, path.join(SKILLS_DIR, name));
  }
  return links;
}

function prune(runtimeDir, keep) {
  if (!fs.existsSync(runtimeDir)) return [];
  const removed = [];
  for (const name of fs.readdirSync(runtimeDir)) {
    if (keep.has(name)) continue;
    const file = path.join(runtimeDir, name);
    if (owned(name, linkTarget(file))) {
      fs.unlinkSync(file);
      removed.push(name);
    }
  }
  return removed;
}

function cmdInstall() {
  const manifest = loadManifest();
  const links = expectedLinks(manifest);
  // Check all conflicts before creating, replacing or pruning any entry.
  const contract = path.join(REFERENCES_DIR, DESIGN_CONTRACT);
  if (!fs.statSync(contract, { throwIfNoEntry: false })?.isFile()) {
    throw new Error('Missing source: ' + contract);
  }
  const references = linkTarget(REFERENCES_LINK);
  if (references !== undefined && references !== REFERENCES_DIR) {
    throw new Error('Refusing to replace external entry: ' + REFERENCES_LINK);
  }
  for (const runtime of RUNTIME_DIRS) {
    for (const [name, target] of links) {
      const source = name === '.scripts' ? target : path.join(target, 'SKILL.md');
      if (name === '.scripts' ? !fs.statSync(source).isDirectory() : !fs.statSync(source).isFile()) throw new Error('Missing source: ' + source);
      const file = path.join(runtime, name);
      const current = linkTarget(file);
      if (current !== undefined && !owned(name, current)) {
        throw new Error('Refusing to replace external entry: ' + file);
      }
    }
  }
  // Shared guidance lives outside skill discovery and the skill pruning loop.
  if (references === undefined) {
    fs.mkdirSync(path.dirname(REFERENCES_LINK), { recursive: true });
    fs.symlinkSync(REFERENCES_DIR, REFERENCES_LINK, 'dir');
    console.log('Installed:', REFERENCES_LINK);
  }
  for (const runtime of RUNTIME_DIRS) {
    fs.mkdirSync(runtime, { recursive: true });
    for (const [name, target] of links) {
      const file = path.join(runtime, name);
      const current = linkTarget(file);
      if (current === target) continue;
      if (current !== undefined) {
        if (!owned(name, current)) throw new Error('Entry changed: ' + file);
        fs.unlinkSync(file);
      }
      fs.symlinkSync(target, file, 'dir');
      console.log(current === undefined ? 'Installed:' : 'Updated:', name);
    }
    for (const name of prune(runtime, links)) console.log('Removed stale link:', name);
    console.log('Runtime:', runtime);
  }
  for (const dir of DEPRECATED_RUNTIME_DIRS) {
    for (const name of prune(dir, new Map())) console.log('Pruned:', name);
  }
}

function cmdUpdate() {
  console.log('Pulling latest changes...');
  execSync('git pull --ff-only', { cwd: ROOT_DIR, stdio: 'inherit' });
  console.log('Running install...');
  cmdInstall();
}

function cmdList() {
  const manifest = loadManifest();
  const skills = getEnabledSkills(manifest);
  if (!skills.length) {
    console.log('No enabled skills found.');
    return;
  }
  const byCategory = {};
  for (const s of skills) {
    const cat = s.category || 'uncategorized';
    if (!byCategory[cat]) byCategory[cat] = [];
    byCategory[cat].push(s.name);
  }
  console.log('Published skills:');
  for (const [cat, names] of Object.entries(byCategory).sort()) {
    console.log(`\n[${cat}]`);
    for (const name of names) {
      console.log(`  - ${name}`);
    }
  }
}

function cmdDoctor() {
  const manifest = loadManifest();
  const manifestNames = new Set((manifest?.skills || []).map(s => s.name));
  const enabledNames = new Set(getEnabledSkills(manifest).map(s => s.name));

  let issues = 0;

  // Check manifest consistency
  const skillEntries = manifest?.skills || [];
  const skillByName = new Map(skillEntries.map((skill) => [skill.name, skill]));
  const allowedInvocation = new Set(['user', 'model']);
  const allowedRole = new Set(['orchestrator', 'discipline', 'renderer', 'adapter']);

  for (const skill of skillEntries) {
    if (!allowedInvocation.has(skill.invocation)) {
      console.log(`[INVALID INVOCATION] ${skill.name}: ${skill.invocation}`);
      issues++;
    }
    if (!allowedRole.has(skill.role)) {
      console.log(`[INVALID ROLE] ${skill.name}: ${skill.role}`);
      issues++;
    }
    if (!Array.isArray(skill.calls)) {
      console.log(`[INVALID CALLS] ${skill.name}: calls must be an array`);
      issues++;
      continue;
    }
    for (const callee of skill.calls) {
      const target = skillByName.get(callee);
      if (!target || (enabledNames.has(skill.name) && !enabledNames.has(target.name))) {
        console.log(`[UNKNOWN CALLEE] ${skill.name} -> ${callee}`);
        issues++;
      } else if (skill.invocation === 'user' && target.invocation !== 'model') {
        console.log(`[ORCHESTRATOR NESTING] ${skill.name} -> ${callee} is not model-invoked`);
        issues++;
      }
    }
    if (!Array.isArray(skill.handoffs)) {
      console.log(`[INVALID HANDOFFS] ${skill.name}: handoffs must be an array`);
      issues++;
    } else {
      for (const targetName of skill.handoffs) {
        const target = skillByName.get(targetName);
        if (!target || (enabledNames.has(skill.name) && !enabledNames.has(target.name))) {
          console.log(`[UNKNOWN HANDOFF] ${skill.name} -> ${targetName}`);
          issues++;
        } else if (targetName === skill.name) {
          console.log(`[SELF HANDOFF] ${skill.name} -> ${targetName}`);
          issues++;
        } else if (
          skill.invocation !== 'user' ||
          !new Set(['orchestrator', 'adapter']).has(skill.role) ||
          target.invocation !== 'user' ||
          !new Set(['orchestrator', 'adapter']).has(target.role)
        ) {
          console.log(`[UNSAFE HANDOFF] ${skill.name} -> ${targetName}: caller and target must be user-invoked orchestrator/adapter skills`);
          issues++;
        }
      }
    }
  }

  for (const name of manifestNames) {
    const skillDir = path.join(SKILLS_DIR, name);
    if (!fs.statSync(skillDir, { throwIfNoEntry: false })?.isDirectory()) {
      console.log(`[MISSING DIR] manifest lists ${name}, but skills/${name}/ does not exist`);
      issues++;
    } else if (!fs.statSync(path.join(skillDir, 'SKILL.md'), { throwIfNoEntry: false })?.isFile()) {
      console.log(`[MISSING SKILL.md] skills/${name}/SKILL.md not found`);
      issues++;
    }
  }

  if (linkTarget(REFERENCES_LINK) !== REFERENCES_DIR ||
      !fs.statSync(path.join(REFERENCES_LINK, DESIGN_CONTRACT), { throwIfNoEntry: false })?.isFile()) {
    console.log('[BAD LINK]', REFERENCES_LINK, 'expected', REFERENCES_DIR, 'with', DESIGN_CONTRACT);
    issues++;
  }
  for (const runtimeDir of RUNTIME_DIRS) {
    for (const [name, target] of expectedLinks(manifest)) {
      const file = path.join(runtimeDir, name);
      const actual = linkTarget(file);
      if (actual !== target || !fs.existsSync(file)) {
        console.log('[BAD LINK]', file, 'expected', target, 'found', actual ?? 'missing or not a link');
        issues++;
      }
    }
    if (!fs.existsSync(runtimeDir)) continue;
    for (const name of fs.readdirSync(runtimeDir)) {
      if (name === '.scripts' || enabledNames.has(name)) continue;
      const file = path.join(runtimeDir, name);
      if (owned(name, linkTarget(file))) {
        console.log('[STALE LINK]', file);
        issues++;
      }
    }
  }

  // Personal data links are optional for standalone installations. Never create data directories.
  for (const [name, marker] of [['canon', 'tasks'], ['wiki', 'queries']]) {
    const dir = path.join(HOME_DIR, '.agents', name);
    if (linkTarget(dir) === undefined) continue;
    if (!fs.statSync(path.join(dir, 'SCHEMA.md'), { throwIfNoEntry: false })?.isFile() ||
        !fs.statSync(path.join(dir, marker), { throwIfNoEntry: false })?.isDirectory()) {
      console.log('[BAD DATA ROOT]', dir, 'expected SCHEMA.md and', marker);
      issues++;
    }
  }

  // Check shared scripts presence (heuristic: list known shared scripts)
  const knownSharedScripts = [
    'common.py', 'note_rule.py', 'review_diff.py', 'run_skill_ab_eval.py',
    'automation_state.py', 'paid_budget.py', 'material_recall.py',
  ];
  for (const script of knownSharedScripts) {
    const scriptPath = path.join(SCRIPTS_DIR, script);
    if (!fs.existsSync(scriptPath)) {
      console.log(`[MISSING SCRIPT] scripts/${script}`);
      issues++;
    }
  }

  if (issues === 0) {
    console.log('Doctor: all checks passed.');
  } else {
    console.log(`Doctor: found ${issues} issue(s).`);
    process.exit(1);
  }
}

function main() {
  const args = process.argv.slice(2);
  const command = args[0] || 'install';

  switch (command) {
    case 'install':
      cmdInstall();
      break;
    case 'update':
      cmdUpdate();
      break;
    case 'list':
      cmdList();
      break;
    case 'doctor':
      cmdDoctor();
      break;
    default:
      console.error(`Unknown command: ${command}`);
      console.error('Usage: agent-skills [install|update|list|doctor]');
      process.exit(1);
  }
}

main();
