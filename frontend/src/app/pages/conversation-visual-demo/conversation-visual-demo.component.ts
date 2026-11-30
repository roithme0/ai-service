import { chatModel } from '../../conversation/chat-model';
import { Component, OnInit, OnDestroy, computed, signal } from '@angular/core';
import {
  ChatUiComponent,
  JSON_ARTIFACT_CAPABILITY,
  type ChatSubmission,
} from '@roithme0/chat-ui/ui';
import { SessionController, type SessionViewState } from '@roithme0/chat-ui/conversation';
import { DemoHeader } from '../../components/demo-header/demo-header.component';
import { chatUsage } from '../../conversation/chat-usage';
import { ConversationVisualDemoTransport } from './conversation-visual-demo-transport';

const VISUAL_DEMO_ERROR_MESSAGE =
  'Die Antwort konnte nicht erstellt werden. Du kannst eine neue Nachricht senden.';
const VISUAL_DEMO_ACTION_ID = 'visual-demo-noop';

const INITIAL_STATE: SessionViewState = {
  snapshot: null,
  admission: 'idle',
  observation: 'connecting',
  turns: [],
  composerDisabled: true,
  composerEditingDisabled: false,
  status: {
    kind: 'loading',
    message: 'Unterhaltung wird gestartet …',
    placement: 'conversation',
  },
};

@Component({
  selector: 'app-conversation-visual-demo',
  imports: [ChatUiComponent, DemoHeader],
  templateUrl: './conversation-visual-demo.component.html',
  styleUrl: './conversation-visual-demo.component.scss',
})
export class ConversationVisualDemo implements OnInit, OnDestroy {
  protected readonly chat = signal<SessionViewState>(INITIAL_STATE);
  protected readonly model = computed(() => chatModel(this.chat().snapshot?.model));
  protected readonly usage = computed(() => chatUsage(this.chat().snapshot?.usage));

  private compatibilityFailure = false;
  private readonly controller = new SessionController(
    new ConversationVisualDemoTransport(),
    (state) => this.publishConversationVisualDemoState(state),
  );

  ngOnInit(): void {
    void this.controller.start({
      artifact_capabilities: [JSON_ARTIFACT_CAPABILITY],
    });
  }

  ngOnDestroy(): void {
    this.controller.dispose();
  }

  private publishConversationVisualDemoState(state: SessionViewState): void {
    if (this.compatibilityFailure) {
      this.chat.set(this.compatibilityError(state));
      return;
    }
    if (state.status?.kind === 'error' && state.status.message === VISUAL_DEMO_ERROR_MESSAGE) {
      this.chat.set({
        ...state,
        status: {
          ...state.status,
          action: { id: VISUAL_DEMO_ACTION_ID, label: 'Demo-Aktion (ohne Funktion)' },
        },
      });
      return;
    }
    this.chat.set(state);
  }

  protected handleMessage(submission: ChatSubmission): void {
    if (this.chat().composerDisabled) return;
    const completedRuns = new Set(
      this.chat().snapshot?.history.flatMap((item) =>
        item.part_kind === 'turn' && item.lifecycle.status === 'completed'
          ? [item.lifecycle.run_id]
          : [],
      ),
    );
    if (completedRuns.size >= 3) {
      this.compatibilityFailure = true;
      this.chat.set(this.compatibilityError(this.chat()));
      return;
    }
    void this.controller.submit(submission.text, submission.acknowledge);
  }

  private compatibilityError(state: SessionViewState): SessionViewState {
    return {
      ...state,
      composerDisabled: true,
      status: {
        kind: 'error',
        placement: 'conversation',
        message: 'App und Backend sind nicht kompatibel.',
      },
    };
  }

  protected handleStatusAction(actionId: string): void {
    if (actionId === VISUAL_DEMO_ACTION_ID) return;
    void this.controller.performAction(actionId);
  }
}
