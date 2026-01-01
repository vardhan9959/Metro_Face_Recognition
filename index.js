const express = require('express');
const multer = require('multer');
const { MongoClient } = require('mongodb');
const Grid = require('gridfs-stream');

const app = express();
const mongoURI = 'mongodb://localhost:27017/mydatabase'; // Replace with your MongoDB URI
let gfs;

// Connect to MongoDB
MongoClient.connect(mongoURI, { useNewUrlParser: true, useUnifiedTopology: true })
    .then(client => {
        const db = client.db();
        gfs = Grid(db, mongoURI);
        console.log('MongoDB connected');
    })
    .catch(err => console.error('MongoDB connection error:', err));

// Set up Multer storage
const storage = multer.memoryStorage(); // Store files in memory
const upload = multer({ storage });

// Endpoint to upload an image
app.post('/upload', upload.single('image'), (req, res) => {
    if (!req.file) {
        return res.status(400).json({ error: 'No file uploaded' });
    }

    const writestream = gfs.createWriteStream({
        filename: req.file.originalname,
        contentType: req.file.mimetype,
    });

    writestream.on('error', (err) => {
        console.error('Error writing to GridFS:', err);
        return res.status(500).json({ error: 'Error uploading file' });
    });

    writestream.on('close', (file) => {
        res.status(200).json({
            message: 'File uploaded successfully',
            file: {
                id: file._id,
                filename: file.filename,
                contentType: file.contentType,
                uploadDate: file.uploadDate,
            },
        });
    });

    writestream.write(req.file.buffer);
    writestream.end();
});

// Endpoint to retrieve an image by filename
app.get('/image/:filename', (req, res) => {
    gfs.files.findOne({ filename: req.params.filename }, (err, file) => {
        if (!file || file.length === 0) {
            return res.status(404).json({ error: 'File not found' });
        }

        const readstream = gfs.createReadStream(file.filename);
        readstream.on('error', (err) => {
            console.error('Error reading from GridFS:', err);
            return res.status(500).json({ error: 'Error retrieving file' });
        });

        res.set('Content-Type', file.contentType);
        readstream.pipe(res);
    });
});

// Start the server
app.listen(3000, () => {
    console.log('Server is running on port 3000');
});
