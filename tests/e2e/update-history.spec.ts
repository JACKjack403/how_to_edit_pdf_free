import { Buffer } from 'node:buffer';
import { expect, test } from '@playwright/test';
import { PDFDocument } from 'pdf-lib';
import * as mupdf from 'mupdf';
test('keeps the status bar at the window edge in light and dark modes', async ({page}) => {
  await page.goto('./');
  const source = await PDFDocument.create(); source.addPage([300,400]);
  await page.locator('.main-toolbar input[type=file]').setInputFiles({name:'paper.pdf',mimeType:'application/pdf',buffer:Buffer.from(await source.save())});
  await expect(page.locator('canvas.page-canvas')).toBeVisible();
  const bar=page.locator('.document-statusbar');
  for (const color of ['rgb(255, 255, 255)', 'rgb(44, 48, 57)']) {
    await page.locator('.theme-switcher').click();
    await expect(page.locator('.main-toolbar')).toHaveCSS('background-color',color);
    await expect(page.locator('.page-wrapper').first()).toHaveCSS('color-scheme','light');
    await expect(bar).toBeVisible();
    expect(await bar.evaluate(el=>Math.abs(innerHeight-el.getBoundingClientRect().bottom))).toBeLessThan(1);
    await expect(page.locator('.app-feedback, .update-history-trigger')).toHaveCount(0);
  }
});

test('changing theme preserves active text edits, form values and export', async ({ page }) => {
  await page.addInitScript(() => { Reflect.deleteProperty(window, 'showSaveFilePicker'); });
  const source = await PDFDocument.create(), sheet = source.addPage([500, 650]);
  sheet.drawText('Original history check', { x: 40, y: 550, size: 16 });
  const field = source.getForm().createTextField('Contact'); field.setText('Baseline'); field.addToPage(sheet, { x: 40, y: 100, width: 220, height: 25 });
  await page.goto('./');
  await page.locator('.main-toolbar input[type=file]').setInputFiles({ name: 'update-history.pdf', mimeType: 'application/pdf', buffer: Buffer.from(await source.save()) });
  await expect(page.locator('canvas.page-canvas')).toBeVisible();
  await page.getByRole('textbox', { name: 'Contact', exact: true }).fill('Keep the form edit');
  await page.getByRole('tab', { name: 'Edit', exact: true }).click();
  await page.locator('.workspace-ribbon').getByRole('button', { name: 'Edit text', exact: true }).click();
  await page.locator('.text-block').filter({ hasText: 'Original history check' }).click();
  await page.getByRole('textbox', { name: 'Edit text on page 1', exact: true }).fill('History preserved 中文');
  await expect(page.locator('.text-edit-layer')).toHaveAttribute('data-preview-text', 'History preserved 中文');
  await page.locator('.theme-switcher').click();
  await page.locator('.theme-switcher').click();
  await expect(page.getByRole('textbox', { name: 'Contact', exact: true })).toHaveValue('Keep the form edit');
  await expect(page.getByRole('button', { name: /^Undo/ })).toBeEnabled();
  const downloading = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Export', exact: true }).click();
  const stream = await (await downloading).createReadStream(), chunks: Buffer[] = [];
  for await (const chunk of stream!) chunks.push(Buffer.from(chunk));
  const bytes = Buffer.concat(chunks), pdf = new mupdf.PDFDocument(bytes), pdfPage = pdf.loadPage(0), text = pdfPage.toStructuredText('');
  try { expect(text.asText()).toContain('History preserved 中文'); expect(text.asText()).not.toContain('Original history check'); }
  finally { text.destroy(); pdfPage.destroy(); pdf.destroy(); }
  expect((await PDFDocument.load(bytes)).getForm().getTextField('Contact').getText()).toBe('Keep the form edit');
});
