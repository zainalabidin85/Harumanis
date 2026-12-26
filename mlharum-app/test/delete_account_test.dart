import 'package:ai_harum/l10n/l10n.dart';
import 'package:ai_harum/screens/delete_account_screen.dart';
import 'package:ai_harum/screens/login_screen.dart';
import 'package:ai_harum/services/version_service.dart';
import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';

Widget app(Widget home) => MaterialApp(
      locale: const Locale('en'),
      localizationsDelegates: AppLocalizations.localizationsDelegates,
      supportedLocales: AppLocalizations.supportedLocales,
      home: home,
    );

DioException refusal(int status, String detail) {
  final options = RequestOptions(path: '/auth/me/delete');
  return DioException(
    requestOptions: options,
    response: Response(
        requestOptions: options, statusCode: status, data: {'detail': detail}),
  );
}

Future<void> submit(WidgetTester tester) async {
  await tester.enterText(find.byType(TextField), 'secret123');
  await tester.pump();
  await tester.tap(find.text('Delete permanently'));
  await tester.pumpAndSettle();
}

void main() {
  testWidgets('does nothing until a password is typed', (tester) async {
    var calls = 0;
    await tester.pumpWidget(
        app(DeleteAccountScreen(deleteAccount: (_) async => calls++)));
    await tester.tap(find.text('Delete permanently'));
    await tester.pump();
    expect(calls, 0);
  });

  testWidgets('deletes, clears the session and returns to login', (tester) async {
    String? sent;
    var cleared = false;
    await tester.pumpWidget(app(DeleteAccountScreen(
      deleteAccount: (p) async => sent = p,
      clearSession: () async => cleared = true,
    )));
    await submit(tester);
    expect(sent, 'secret123');
    expect(cleared, isTrue);
    expect(find.byType(LoginScreen), findsOneWidget);
    expect(find.text('Your account has been deleted.'), findsOneWidget);
  });

  for (final (status, detail, message) in [
    (400, 'wrong_password', 'Wrong password.'),
    (409, 'paid_order', 'You have a paid order that is not settled yet. Contact admin@unitani.com.'),
    (500, 'boom', 'Could not delete the account. Check your connection and try again.'),
  ]) {
    testWidgets('$detail keeps the user signed in', (tester) async {
      var cleared = false;
      await tester.pumpWidget(app(DeleteAccountScreen(
        deleteAccount: (_) async => throw refusal(status, detail),
        clearSession: () async => cleared = true,
      )));
      await submit(tester);
      expect(find.text(message), findsOneWidget);
      expect(cleared, isFalse);
      expect(find.byType(LoginScreen), findsNothing);
    });
  }

  test('updates point to Google Play, never an APK', () {
    expect(VersionService.storeUrl,
        'https://play.google.com/store/apps/details?id=my.aiharum.aiharum');
  });
}
