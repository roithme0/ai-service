import { TestBed } from '@angular/core/testing';
import { describe, expect, it } from 'vitest';
import { ImagePlaceholderComponent } from './image-placeholder.component';

describe('ImagePlaceholderComponent', () => {
  it('shows an accessible error', () => {
    const fixture = TestBed.createComponent(ImagePlaceholderComponent);
    fixture.componentRef.setInput('error', 'Unable to load image');
    fixture.detectChanges();
    const alert = (fixture.nativeElement as HTMLElement).querySelector('[role="alert"]');
    expect(alert?.textContent).toContain('Unable to load image');
  });
});
