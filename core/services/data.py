from typing import List, Optional

from core.models.data import FAQ, News

async def get_faqs(search: Optional[str] = None) -> List[FAQ]:
    query = FAQ.objects.filter(is_active=True)

    if search:
        query = query.filter(question__icontains=search, answer__icontains=search)

    return [faq async for faq in query]
    

async def get_news_by_id(news_id: int) -> News:
    return await News.objects.aget(id=news_id)


async def update_news(news: News, sent_count: int, error_count: int) -> News:
    news.sent_count = sent_count
    news.error_count = error_count
    await news.asave()
    return news