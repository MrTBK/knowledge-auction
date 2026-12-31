import fs from 'node:fs';
import path from 'node:path';
import { DEFAULT_DB_PATH, importQuestionBank, openDatabase } from './database.js';

const bankPath = process.argv[2] ?? path.resolve(process.cwd(), 'data', 'question_bank.json');
if (!fs.existsSync(bankPath)) {
  console.error(`Question bank JSON not found at: ${bankPath}`);
  process.exit(1);
}

const raw = JSON.parse(fs.readFileSync(bankPath, 'utf-8'));
const db = openDatabase(DEFAULT_DB_PATH);

console.log(`Importing ${raw.questions?.length ?? 0} questions into ${DEFAULT_DB_PATH}...`);
const report = importQuestionBank(db, raw);
console.log('Import complete:', JSON.stringify(report, null, 2));
