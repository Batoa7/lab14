# Ажил 3: Self-healing локатор

- AI: Claude Sonnet 5.5 (claude-sonnet-5-5), Claude Code-ийн тусдаа агент
- Огноо: 2026-12-16
- AI-д зөвхөн доорх prompt болон demo-v2.html-ийн DOM-ыг өгсөн.

## Prompt

Playwright тест `page.locator('#loginBtn').click()` гэж нэвтрэх товч дардаг байсан. Хуудас шинэчлэгдээд id алга болсон тул TimeoutError өгч байна. Шинэ хуудасны DOM:

```html
<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>
```

Эвдэрсэн `#loginBtn` локаторын оронд шинэ локатор санал болго (нэг үндсэн санал + 1-2 нөөц). Санал бүрийн итгэлцлийн түвшин (жишээ нь 0-100%) болон үндэслэлээ тайлбарла: яагаад энэ элемент нь хуучин #loginBtn-тэй ижил гэж үзэж байгаа вэ, ирээдүйд юунаас болж эвдэрч болох вэ.

## AI-ийн хариулт (түүхий)

### Үндсэн санал (итгэлцэл: ~92%)

```ts
page.getByRole('button', { name: 'Нэвтрэх' })
```

Хэрэв хуудсанд өөр "Нэвтрэх" товч нэмэгдвэл form-оор нарийсгана:

```ts
page.locator('form.auth-form').getByRole('button', { name: 'Нэвтрэх' })
```

Үндэслэл:
- Үүрэг (role) ижил: `#loginBtn` нь нэвтрэх үйлдлийг эхлүүлдэг товч байсан. Шинэ DOM дахь `<button type="submit">Нэвтрэх</button>` нь нэвтрэх формын цорын ганц submit товч бөгөөд текст нь шууд "Нэвтрэх". Хуудсан дээр өөр button байхгүй тул давхцахгүй (strict mode-д нэг элемент таарна).
- Хэрэглэгчид харагдах шинж чанарт суурилсан: role + accessible name нь id/class-аас илүү тогтвортой, Playwright-ийн зөвлөдөг арга.
- Сул тал: текст өөрчлөгдвөл ("Орох" г.м.), олон хэлтэй болговол, өөр "Нэвтрэх" товч нэмэгдвэл (strict mode violation), товчийг `<a>` болговол эвдэнэ.
- `#loginBtn` нь тестэд зориулсан тогтвортой hook байсан, шинэ DOM-д ийм hook (data-testid) байхгүй тул 100% итгэлтэй гэж хэлэхгүй. Хуучин DOM-ыг харахгүй байгаа учир "адил элемент" гэдэг нь тайлбар, нэр, байрлалаас хийсэн дүгнэлт.

### Нөөц 1 (итгэлцэл: ~80%)

```ts
page.locator('form.auth-form button[type="submit"]')
```

- Яагаад адил: формын submit товч нь функцийн хувьд нэвтрэх товчтой тэнцүү, текстээс хамаарахгүй тул орчуулга/текст солигдоход тэсвэртэй.
- Эвдрэх нөхцөл: `auth-form` class нэр солигдох, өөр `auth-form` нэмэгдэх, товч `type="button"` болох, форм дотор өөр submit товч нэмэгдэх.

### Нөөц 2 (итгэлцэл: ~60%)

```ts
page.locator('button.btn.btn-primary')
```

- Яагаад адил: хуудсан дээрх цорын ганц үндсэн (primary) товч.
- Эвдрэх нөхцөл: дизайны class тул дахин дизайн хийхэд хамгийн түрүүнд өөрчлөгдөнө. Өөр primary товч нэмэгдвэл strict mode алдаа өгнө.

### Зөвлөмж

Хөгжүүлэгчээс `data-testid="login-submit"` нэмүүлж `page.getByTestId('login-submit')` ашиглах нь хамгийн тогтвортой. Одоохондоо `getByRole`-ийг ашиглаж, боломжтой үед testid-д шилжихийг зөвлөе.
