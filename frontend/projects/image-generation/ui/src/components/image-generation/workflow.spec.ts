import { describe, expect, it } from 'vitest';
import { initialWorkflow, startSubmission } from './workflow';

describe('image generation workflow', () => {
  it('starts generating with the submitted instructions', () => {
    const workflow = startSubmission(initialWorkflow(), 'A red kite');
    expect(workflow.activity).toBe('generating');
    expect(workflow.submitted).toBe('A red kite');
  });
});
