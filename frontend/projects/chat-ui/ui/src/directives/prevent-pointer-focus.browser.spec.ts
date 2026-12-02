import { Component } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { describe, expect, it } from 'vitest';
import { PreventPointerFocusDirective } from './prevent-pointer-focus.directive';

@Component({
  imports: [PreventPointerFocusDirective],
  template: '<button aiChatPreventPointerFocus>Action</button>',
})
class TestHost {}

describe('PreventPointerFocusDirective', () => {
  it('prevents the pointer down default action', () => {
    const fixture = TestBed.createComponent(TestHost);
    fixture.detectChanges();
    const button = (fixture.nativeElement as HTMLElement).querySelector('button');
    const event = new PointerEvent('pointerdown', { bubbles: true, cancelable: true });
    button?.dispatchEvent(event);
    expect(event.defaultPrevented).toBe(true);
  });
});
