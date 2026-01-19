import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from bot.telegram_bot import id_command, status_command, vip_command, search_command, list_command, button_callback, message_handler
from bot.models import Session

@pytest.mark.asyncio
async def test_id_command():
    update = AsyncMock()
    update.message.from_user.id = 12345
    await id_command(update, None)
    update.message.reply_text.assert_called_with("Your Telegram ID is: 12345")

@pytest.mark.asyncio
async def test_status_command_no_vip():
    update = AsyncMock()
    update.message.from_user.id = 12345
    with patch('bot.telegram_bot.get_db') as mock_get_db:
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        mock_get_db.return_value = iter([mock_db])
        await status_command(update, None)
        update.message.reply_text.assert_called_with("You do not have VIP access.")

@pytest.mark.asyncio
async def test_vip_command():
    update = AsyncMock()
    await vip_command(update, None)
    update.message.reply_text.assert_called_with("Please choose a VIP package:", reply_markup=MagicMock())

@pytest.mark.asyncio
async def test_s_command_no_vip():
    update = AsyncMock()
    update.message.from_user.id = 12345
    with patch('bot.telegram_bot.get_db') as mock_get_db:
        mock_db = MagicMock()
        mock_db.query.return_value.filter.return_value.first.return_value = None
        mock_get_db.return_value = iter([mock_db])
        with patch('bot.telegram_bot.vip_command') as mock_vip_command:
            await search_command(update, None)
            mock_vip_command.assert_called_once()
