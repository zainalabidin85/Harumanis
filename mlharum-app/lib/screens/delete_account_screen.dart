import 'package:dio/dio.dart';
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import '../l10n/l10n.dart';
import '../services/api_service.dart';
import '../services/auth_service.dart';
import '../services/push_notification_service.dart';
import '../theme.dart';
import 'login_screen.dart';

/// Permanently deletes the signed-in account after a password check.
class DeleteAccountScreen extends StatefulWidget {
  const DeleteAccountScreen({
    super.key,
    this.deleteAccount = ApiService.deleteAccount,
    this.clearSession = _clearSession,
  });

  final Future<void> Function(String password) deleteAccount;
  final Future<void> Function() clearSession;

  static Future<void> _clearSession() async {
    await AuthService.logout();
    await PushNotificationService.forgetToken();
  }

  @override
  State<DeleteAccountScreen> createState() => _DeleteAccountScreenState();
}

class _DeleteAccountScreenState extends State<DeleteAccountScreen> {
  final _passwordCtrl = TextEditingController();
  bool _deleting = false;
  String? _error;

  @override
  void dispose() {
    _passwordCtrl.dispose();
    super.dispose();
  }

  Future<void> _delete() async {
    final l10n = context.l10n;
    setState(() { _deleting = true; _error = null; });
    try {
      await widget.deleteAccount(_passwordCtrl.text);
    } catch (e) {
      final data = e is DioException ? e.response?.data : null;
      final reason = data is Map ? data['detail'] : null;
      if (!mounted) return;
      setState(() {
        _deleting = false;
        _error = switch (reason) {
          'wrong_password' => l10n.deleteAccountWrongPassword,
          'paid_order' => l10n.deleteAccountPaidOrder,
          'staff' => l10n.deleteAccountStaff,
          _ => l10n.deleteAccountFailed,
        };
      });
      return;
    }
    // The account is gone from here on; a local cleanup problem must not look like a failure.
    try {
      await widget.clearSession();
    } catch (_) {}
    if (!mounted) return;
    final messenger = ScaffoldMessenger.of(context);
    Navigator.pushAndRemoveUntil(
      context,
      MaterialPageRoute(builder: (_) => const LoginScreen()),
      (_) => false,
    );
    messenger.showSnackBar(SnackBar(content: Text(l10n.deleteAccountDone)));
  }

  @override
  Widget build(BuildContext context) {
    final l10n = context.l10n;
    return PopScope(
      canPop: !_deleting,
      child: Scaffold(
        backgroundColor: kBg,
        appBar: AppBar(title: Text(l10n.deleteAccount)),
        body: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 24, 20, 40),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text(l10n.deleteAccountBody,
                  style: GoogleFonts.poppins(fontSize: 14, color: kText1)),
              const SizedBox(height: 12),
              Text(l10n.deleteAccountBeli,
                  style: GoogleFonts.poppins(fontSize: 14, color: kText1)),
              const SizedBox(height: 24),
              Text(l10n.deleteAccountPasswordPrompt,
                  style: GoogleFonts.poppins(fontSize: 13, color: kText2)),
              const SizedBox(height: 8),
              TextField(
                controller: _passwordCtrl,
                obscureText: true,
                enabled: !_deleting,
                onChanged: (_) => setState(() {}),
                decoration: InputDecoration(
                  labelText: l10n.commonPassword,
                  prefixIcon: const Icon(Icons.lock_outline),
                ),
              ),
              if (_error != null) ...[
                const SizedBox(height: 12),
                Text(_error!,
                    style: GoogleFonts.poppins(fontSize: 13, color: kRed)),
              ],
              const SizedBox(height: 24),
              ElevatedButton(
                style: ElevatedButton.styleFrom(backgroundColor: kRed),
                onPressed:
                    _deleting || _passwordCtrl.text.isEmpty ? null : _delete,
                child: _deleting
                    ? const SizedBox(
                        height: 20,
                        width: 20,
                        child: CircularProgressIndicator(
                            color: Colors.white, strokeWidth: 2.5))
                    : Text(l10n.deleteAccountButton),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
