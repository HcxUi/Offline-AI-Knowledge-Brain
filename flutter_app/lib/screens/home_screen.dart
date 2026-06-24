import 'package:flutter/material.dart';
import 'package:file_selector/file_selector.dart';
import 'package:google_fonts/google_fonts.dart';
import '../services/api_service.dart';
import 'chat_screen.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final ApiService _apiService = ApiService();
  bool _isUploading = false;
  List<String> _uploadedFiles = [];

  Future<void> _pickAndUploadFile() async {
    const XTypeGroup typeGroup = XTypeGroup(
      label: 'pdfs',
      extensions: <String>['pdf'],
    );
    final XFile? xFile = await openFile(acceptedTypeGroups: <XTypeGroup>[typeGroup]);

    if (xFile != null) {
      setState(() => _isUploading = true);

      try {
        final response = await _apiService.uploadFile(xFile);
        setState(() {
          _uploadedFiles.add(response['filename']);
          _isUploading = false;
        });
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Processed: ${response['filename']}')),
          );
        }
      } catch (e) {
        setState(() => _isUploading = false);
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Error: $e'), backgroundColor: Colors.red),
          );
        }
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [Colors.blueGrey.shade900, Colors.black],
          ),
        ),
        child: SafeArea(
          child: Padding(
            padding: const EdgeInsets.all(24.0),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Knowledge Brain',
                  style: GoogleFonts.outfit(
                    fontSize: 32,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ),
                Text(
                  'Your private offline AI second brain.',
                  style: GoogleFonts.outfit(
                    fontSize: 16,
                    color: Colors.white70,
                  ),
                ),
                const SizedBox(height: 40),
                _buildUploadCard(),
                const SizedBox(height: 30),
                Text(
                  'Recent Documents',
                  style: GoogleFonts.outfit(
                    fontSize: 20,
                    fontWeight: FontWeight.w600,
                    color: Colors.white,
                  ),
                ),
                const SizedBox(height: 15),
                Expanded(
                  child: _uploadedFiles.isEmpty
                      ? _buildEmptyState()
                      : _buildFileList(),
                ),
                _buildChatButton(),
              ],
            ),
          ),
        ),
      ),
    );
  }

  Widget _buildUploadCard() {
    return InkWell(
      onTap: _isUploading ? null : _pickAndUploadFile,
      child: Container(
        padding: const EdgeInsets.all(30),
        decoration: BoxDecoration(
          color: Colors.white.withOpacity(0.05),
          borderRadius: BorderRadius.circular(20),
          border: Border.all(color: Colors.white.withOpacity(0.1)),
        ),
        child: Column(
          children: [
            Icon(
              _isUploading ? Icons.hourglass_empty : Icons.cloud_upload_outlined,
              size: 50,
              color: Colors.blueAccent,
            ),
            const SizedBox(height: 15),
            Text(
              _isUploading ? 'Processing Document...' : 'Upload PDF Document',
              style: GoogleFonts.outfit(
                fontSize: 18,
                fontWeight: FontWeight.w500,
                color: Colors.white,
              ),
            ),
            const SizedBox(height: 5),
            Text(
              'We\'ll chunk and embed it locally.',
              style: GoogleFonts.outfit(
                fontSize: 14,
                color: Colors.white38,
              ),
            ),
            if (_isUploading) ...[
              const SizedBox(height: 20),
              const LinearProgressIndicator(color: Colors.blueAccent),
            ],
          ],
        ),
      ),
    );
  }

  Widget _buildFileList() {
    return ListView.builder(
      itemCount: _uploadedFiles.length,
      itemBuilder: (context, index) {
        return Container(
          margin: const EdgeInsets.only(bottom: 10),
          decoration: BoxDecoration(
            color: Colors.white.withOpacity(0.03),
            borderRadius: BorderRadius.circular(12),
          ),
          child: ListTile(
            leading: const Icon(Icons.picture_as_pdf, color: Colors.redAccent),
            title: Text(
              _uploadedFiles[index],
              style: const TextStyle(color: Colors.white),
            ),
            trailing: const Icon(Icons.check_circle, color: Colors.green, size: 18),
          ),
        );
      },
    );
  }

  Widget _buildEmptyState() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.description_outlined, size: 60, color: Colors.white12),
          const SizedBox(height: 10),
          Text(
            'No documents uploaded yet.',
            style: GoogleFonts.outfit(color: Colors.white24),
          ),
        ],
      ),
    );
  }

  Widget _buildChatButton() {
    return SizedBox(
      width: double.infinity,
      child: ElevatedButton(
        style: ElevatedButton.styleFrom(
          backgroundColor: Colors.blueAccent,
          foregroundColor: Colors.white,
          padding: const EdgeInsets.symmetric(vertical: 18),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
        ),
        onPressed: () {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (context) => const ChatScreen()),
          );
        },
        child: Text(
          'Start Chatting',
          style: GoogleFonts.outfit(fontSize: 18, fontWeight: FontWeight.bold),
        ),
      ),
    );
  }
  
}
