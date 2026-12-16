# Ажил 2: Код → нэгжийн тест

- AI: Claude Sonnet 5.5 (claude-sonnet-5-5), Claude Code-ийн тусдаа агент (хоёр тусдаа агент: нэг нь бүтэн файлтай, нөгөө нь зөвхөн кодтой)
- Огноо: 2026-12-16

## Prompt A: бүтэн файл (спецификаци + код) → tests_ai/

> Чи туршлагатай Python тестийн инженер. validators.py файлыг (docstring дахь спецификаци + код) бүтнээр нь унш. Өөр файл бүү унш.
>
> Энэ модульд pytest тестүүд бич: зааг утгууд, алдааны замууд, @pytest.mark.parametrize ашигла. Docstring дахь СПЕЦИФИКАЦИ нь үнэн. Хэрэв код спецификациас зөрвөл тестийг СПЕЦИФИКАЦИЙН дагуу бич (кодын одоогийн үр дүнд тааруулж болохгүй).
>
> Тестээ tests_ai/test_validators.py файлд бич (`import validators`). validators.py-г бүү өөрчил, тест бүү ажиллуул, өөр файл бүү үүсгэ. Дууссаны дараа хэдэн тест бичсэн, кодын аль хэсэг спецификациас зөрж байна гэж бодож байгаагаа товч тайлагна.

### AI-ийн хариулт (гол хэсэг)

> 10 тестийн функц бичсэн (parametrize-тэй ~70 тест). Тест ажиллуулаагүй.
>
> Кодын спецификациас зөрж байгаа хэсэг (is_valid_email), тестүүд эдгээрийг FAIL болгох ёстой:
> 1. Дүрэм 1: '@' яг нэг байх ёстой, харин код зөвхөн `"@" in email` шалгадаг. Тиймээс "a@@b.co", "a@b@c.co" буруугаар True буцаана.
> 2. Дүрэм 2: '@'-ийн дараа '.' байх ёстой, харин код үүнийг шалгадаггүй. Тиймээс "user@domain", "a@b", "user@", "a.b@domain" буруугаар True буцаана.
> 3. Дүрэм 3: '@'-ийн өмнөх хэсэг хоосон биш байх ёстой, харин код үүнийг шалгадаггүй. Тиймээс "@b.co" буруугаар True буцаана.
> 4. Дүрэм 4 (test.com) зөв хэрэгжсэн. Код `endswith("@test.com")` ашигладаг тул тэр тестүүд PASS болно.
>
> password_strength нь спецификацтай нийцэж байна. Спецификацид тодорхойгүй зүйл (том жижиг үсэг, сабдомэйн test.com, unicode тоо) тестэд оруулаагүй.

(AI "~70" гэж хэлсэн ч бодитоор pytest 53 тест цуглуулсан, results/pytest-ai-before.txt.)

## Prompt B: зөвхөн код (docstring-гүй) → tests_ai_code_only/

> Чи туршлагатай Python тестийн инженер. Доорх Python модульд (validators.py) pytest тестүүд бич: зааг утгууд, алдааны замууд, @pytest.mark.parametrize ашигла.
>
> (validators.py-ийн хоёр функцийн код, docstring-гүй)
>
> Тестээ tests_ai_code_only/test_validators_code_only.py файлд бич (`import validators`). Ямар ч өөр файл бүү унш, тест бүү ажиллуул, өөр файл бүү үүсгэ.

### AI-ийн хариулт (гол хэсэг)

> 6 тест функц (+ нэмэлт 3), параметрчлэлээр ~53 кейс.
> - test_is_valid_email_accepts: "@" агуулсан, "@test.com"-оор төгсөөгүй хаягууд. Жишээ нь "a@b", "@", "user@TEST.COM" (том жижиг үсгийг ялгана), "user@mytest.com", "user@test.com.au".
> - test_is_valid_email_rejects: "@" байхгүй болон "@test.com"-оор төгссөн.
> - test_is_valid_email_non_string_raises: None, int, float, list, dict оруулахад TypeError эсвэл AttributeError гарна гэж шалгана.
> - password_strength: weak/medium/strong, 7/8 зааг, non-sized оролт TypeError.
>
> Таамаглал: validators.py-г уншаагүй тул None, int, float, list, dict оруулахад TypeError эсвэл AttributeError гарна гэж өгөгдсөн кодоос л таамагласан.
