import fs from 'node:fs';
import path from 'node:path';
import { DEFAULT_DB_PATH, exportQuestionBank, openDatabase } from './database.js';

const outPath = process.argv[2] ?? path.resolve(process.cwd(), 'data', 'exported_bank.json');
const categoryId = process.argv[3];

const db = openDatabase(DEFAULT_DB_PATH);
const payload = exportQuestionBank(db, categoryId);
fs.mkdirSync(path.dirname(outPath), { recursive: true });
fs.writeFileSync(outPath, JSON.stringify(payload, null, 2), 'utf-8');
console.log(`Exported ${payload.categories.length} categories and ${payload.questions.length} questions to ${outPath}`);
