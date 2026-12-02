import { TestBed } from '@angular/core/testing';
import { describe, expect, it } from 'vitest';
import { DemoTag } from './demo-tag.component';

describe('DemoTag', () => {
  it('displays its label', () => {
    const fixture = TestBed.createComponent(DemoTag);
    fixture.componentRef.setInput('label', 'Preview');
    fixture.detectChanges();
    expect((fixture.nativeElement as HTMLElement).textContent).toContain('Preview');
  });
});
