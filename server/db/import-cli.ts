import fs from 'node:fs';
import { DEFAULT_DB_PATH, importQuestionBank, openDatabase } from './database.js';

const filePath = process.argv[2];
if (!filePath || !fs.existsSync(filePath)) {
  console.error('Usage: npm run db:import -- <path-to-json>');
  process.exit(1);
}

const payload = JSON.parse(fs.readFileSync(filePath, 'utf-8'));
const db = openDatabase(DEFAULT_DB_PATH);
const result = importQuestionBank(db, payload);
console.log(JSON.stringify(result, null, 2));
