"""Data-only backfill for placeholder chat titles.

Approved curated mapping (conversation id: original -> new, first user message):

    7:  'New Conversation' -> 'About the Assistant'         ('who are you')
    9:  'New Conversation' -> 'Sick Leave Entitlement'      ('how many sick leaves are available?')
    11: 'New Conversation' -> 'Skills and Expertise'        ('skills having')
    12: 'New Conversation' -> 'Professional Qualifications' ('qualifications')

Safeguards:
- Only a conversation whose current title exactly equals the recorded original
  is a candidate; meaningful or subsequently edited titles are never replaced.
- The conversation must have at least one user message, and the first user
  message must exactly match the approved value from the assessment.
- Conversations 8, 16 and 17 have no user messages and are never changed.
- The reverse function restores an original title only while the current title
  is exactly the value written by the forward pass, so titles edited by users
  after this migration are preserved.
- There are no schema operations and no writes to messages, users, documents,
  embeddings, or any other table.
"""

from django.db import migrations


# (conversation id, original title, new title, approved first user message)
APPROVED_TITLES = (
    (7, 'New Conversation', 'About the Assistant', 'who are you'),
    (9, 'New Conversation', 'Sick Leave Entitlement', 'how many sick leaves are available?'),
    (11, 'New Conversation', 'Skills and Expertise', 'skills having'),
    (12, 'New Conversation', 'Professional Qualifications', 'qualifications'),
)


def apply_curated_titles(apps, schema_editor):
    Conversation = apps.get_model('chat', 'Conversation')
    Message = apps.get_model('chat', 'Message')

    for conversation_id, original, new_title, expected_message in APPROVED_TITLES:
        conversation = Conversation.objects.filter(id=conversation_id).first()
        if conversation is None or conversation.title != original:
            continue

        first = (
            Message.objects.filter(conversation_id=conversation_id, role='user')
            .order_by('created_at', 'id')
            .first()
        )
        if first is None or (first.content or '') != expected_message:
            continue
        if new_title == original:
            continue

        Conversation.objects.filter(id=conversation_id, title=original).update(
            title=new_title
        )


def restore_original_titles(apps, schema_editor):
    Conversation = apps.get_model('chat', 'Conversation')

    for conversation_id, original, new_title, _expected_message in APPROVED_TITLES:
        conversation = Conversation.objects.filter(id=conversation_id).first()
        if conversation is None or conversation.title != new_title:
            continue

        Conversation.objects.filter(id=conversation_id, title=new_title).update(
            title=original
        )


class Migration(migrations.Migration):

    dependencies = [
        ('chat', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(apply_curated_titles, restore_original_titles),
    ]
