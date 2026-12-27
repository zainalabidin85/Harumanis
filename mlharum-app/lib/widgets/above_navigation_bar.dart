import 'package:flutter/material.dart';

/// Keeps every screen clear of the phone's navigation buttons. Android 15+
/// draws apps edge to edge, which put map controls and the end of long pages
/// behind them. Used once, as MaterialApp's builder.
Widget aboveNavigationBar(BuildContext context, Widget? child) => ColoredBox(
      color: Colors.black,
      child: SafeArea(top: false, left: false, right: false, child: child!),
    );
