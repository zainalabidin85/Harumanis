import 'package:ai_harum/l10n/l10n.dart';
import 'package:ai_harum/screens/home_screen.dart';
import 'package:ai_harum/widgets/above_navigation_bar.dart';
import 'package:flutter/material.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';

/// vivo V2446: 720x1600 at 300 dpi, status bar 75 px, three-button bar 79 px.
void useSmallPhone(WidgetTester tester) {
  tester.view.physicalSize = const Size(720, 1600);
  tester.view.devicePixelRatio = 1.875;
  tester.view.padding = const FakeViewPadding(top: 75, bottom: 79);
  tester.view.viewPadding = const FakeViewPadding(top: 75, bottom: 79);
  addTearDown(tester.view.reset);
}

Widget app(Widget home, {String lang = 'ms'}) => MaterialApp(
      locale: Locale(lang),
      localizationsDelegates: AppLocalizations.localizationsDelegates,
      supportedLocales: AppLocalizations.supportedLocales,
      builder: aboveNavigationBar,
      home: home,
    );

void main() {
  testWidgets('screens end above the navigation buttons', (tester) async {
    useSmallPhone(tester);
    await tester.pumpWidget(app(const Scaffold(body: SizedBox.expand(key: Key('body')))));
    expect(tester.getRect(find.byKey(const Key('body'))).bottom,
        moreOrLessEquals((1600 - 79) / 1.875));
  });

  testWidgets('the keyboard does not add a second gap', (tester) async {
    useSmallPhone(tester);
    tester.view.padding = const FakeViewPadding(top: 75);
    tester.view.viewInsets = const FakeViewPadding(bottom: 600);
    await tester.pumpWidget(app(const Scaffold(body: SizedBox.expand(key: Key('body')))));
    expect(tester.getRect(find.byKey(const Key('body'))).bottom,
        moreOrLessEquals(1000 / 1.875));
  });

  for (final (lang, prompt, notice) in [
    ('ms', 'Apa anda ingin lakukan hari ini?', 'Bukan aplikasi rasmi kerajaan'),
    ('en', 'What would you like to do today?', 'Not an official government app'),
  ]) {
    testWidgets('home header lines do not overlap ($lang)', (tester) async {
      FlutterSecureStorage.setMockInitialValues({});
      useSmallPhone(tester);
      await tester.pumpWidget(app(const HomeScreen(), lang: lang));
      await tester.pump(const Duration(seconds: 2));
      final title = find.descendant(
          of: find.byType(FlexibleSpaceBar), matching: find.text('Ai-Harumanis'));
      final tops = [for (final e in title.evaluate()) tester.getRect(find.byWidget(e.widget)).top]..sort();
      expect(tester.getRect(find.text(prompt)).bottom, lessThanOrEqualTo(tops.last));
      await tester.scrollUntilVisible(find.text(notice), 200,
          scrollable: find.byType(Scrollable).first);
      expect(find.text(notice), findsOneWidget);
    });
  }
}
