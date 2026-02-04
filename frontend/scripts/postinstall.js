#!/usr/bin/env node
/**
 * Re-apply schema-utils patches after npm install.
 * Fixes "Cannot read properties of undefined (reading 'date')" from ajv-keywords
 * when formatMinimum/formatMaximum are used without ajv-formats.
 */
const fs = require('fs');
const path = require('path');

const root = path.join(__dirname, '..', 'node_modules');

const patches = [
  {
    file: path.join(root, 'fork-ts-checker-webpack-plugin', 'node_modules', 'schema-utils', 'dist', 'validate.js'),
    from: "(0, _ajvKeywords.default)(ajv, ['instanceof', 'formatMinimum', 'formatMaximum', 'patternRequired']); // Custom keywords",
    to: "(0, _ajvKeywords.default)(ajv, ['instanceof', 'patternRequired']); // Custom keywords (omit formatMinimum/formatMaximum)"
  },
  {
    file: path.join(root, 'babel-loader', 'node_modules', 'schema-utils', 'dist', 'validate.js'),
    from: "ajvKeywords(ajv, ['instanceof', 'formatMinimum', 'formatMaximum', 'patternRequired']); // Custom keywords",
    to: "ajvKeywords(ajv, ['instanceof', 'patternRequired']); // Custom keywords (omit formatMinimum/formatMaximum)"
  },
  {
    file: path.join(root, 'file-loader', 'node_modules', 'schema-utils', 'dist', 'validate.js'),
    from: 'ajvKeywords(ajv, ["instanceof", "formatMinimum", "formatMaximum", "patternRequired"]); // Custom keywords',
    to: 'ajvKeywords(ajv, ["instanceof", "patternRequired"]); // Custom keywords (omit formatMinimum/formatMaximum)'
  }
];

for (const { file, from, to } of patches) {
  if (fs.existsSync(file)) {
    let content = fs.readFileSync(file, 'utf8');
    if (content.includes(from)) {
      content = content.replace(from, to);
      fs.writeFileSync(file, content);
      console.log('Patched:', path.relative(root, file));
    }
  }
}
