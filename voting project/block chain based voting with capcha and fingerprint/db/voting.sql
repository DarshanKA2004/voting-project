-- --------------------------------------------------------
-- Host:                         127.0.0.1
-- Server version:               5.0.17-nt - MySQL Community Edition (GPL)
-- Server OS:                    Win32
-- HeidiSQL Version:             9.4.0.5174
-- --------------------------------------------------------

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET NAMES utf8 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;


-- Dumping database structure for facebvotingwebfp
CREATE DATABASE IF NOT EXISTS `facebvotingwebfp` /*!40100 DEFAULT CHARACTER SET latin1 */;
USE `facebvotingwebfp`;

-- Dumping structure for table facebvotingwebfp.candidates
CREATE TABLE IF NOT EXISTS `candidates` (
  `id` int(11) NOT NULL auto_increment,
  `cname` varchar(150) NOT NULL default '0',
  `party` varchar(150) NOT NULL default '0',
  `symbol` varchar(150) NOT NULL default '0',
  `cid` int(11) NOT NULL default '0',
  PRIMARY KEY  (`id`),
  KEY `FK_candidates_constituencies` (`cid`),
  CONSTRAINT `FK_candidates_constituencies` FOREIGN KEY (`cid`) REFERENCES `constituencies` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table facebvotingwebfp.candidates: ~2 rows (approximately)
/*!40000 ALTER TABLE `candidates` DISABLE KEYS */;
INSERT INTO `candidates` (`id`, `cname`, `party`, `symbol`, `cid`) VALUES
	(1, 'yeddyurappa', 'bjp', 'bjp.jpg', 1),
	(2, 'siddharamayya', 'congress', 'congress.png', 1);
/*!40000 ALTER TABLE `candidates` ENABLE KEYS */;

-- Dumping structure for table facebvotingwebfp.constituencies
CREATE TABLE IF NOT EXISTS `constituencies` (
  `id` int(11) NOT NULL auto_increment,
  `consname` varchar(150) NOT NULL default '0',
  `status` varchar(150) NOT NULL default '0',
  PRIMARY KEY  (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table facebvotingwebfp.constituencies: ~2 rows (approximately)
/*!40000 ALTER TABLE `constituencies` DISABLE KEYS */;
INSERT INTO `constituencies` (`id`, `consname`, `status`) VALUES
	(1, 'shivamogga', 'Active'),
	(2, 'mandya', 'Active');
/*!40000 ALTER TABLE `constituencies` ENABLE KEYS */;

-- Dumping structure for table facebvotingwebfp.eauthority
CREATE TABLE IF NOT EXISTS `eauthority` (
  `id` int(11) NOT NULL auto_increment,
  `userid` varchar(150) NOT NULL default '0',
  `pass` varchar(150) NOT NULL default '0',
  PRIMARY KEY  (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table facebvotingwebfp.eauthority: ~1 rows (approximately)
/*!40000 ALTER TABLE `eauthority` DISABLE KEYS */;
INSERT INTO `eauthority` (`id`, `userid`, `pass`) VALUES
	(1, 'abc123', '123');
/*!40000 ALTER TABLE `eauthority` ENABLE KEYS */;

-- Dumping structure for table facebvotingwebfp.nomination
CREATE TABLE IF NOT EXISTS `nomination` (
  `id` int(11) NOT NULL auto_increment,
  `fullname` varchar(150) NOT NULL default '0',
  `age` varchar(150) NOT NULL default '0',
  `address` varchar(500) NOT NULL default '0',
  `qualification` varchar(150) NOT NULL default '0',
  `annualincome` varchar(150) NOT NULL default '0',
  `partyname` varchar(150) NOT NULL default '0',
  `candidateimage` varchar(150) NOT NULL default '0',
  `phone` varchar(150) NOT NULL default '0',
  `email` varchar(150) NOT NULL default '0',
  `gender` varchar(150) NOT NULL default '0',
  `password` varchar(150) NOT NULL default '0',
  `cid` int(11) NOT NULL default '0',
  `status` varchar(50) NOT NULL default '0',
  PRIMARY KEY  (`id`),
  KEY `FK_nomination_constituencies` (`cid`),
  CONSTRAINT `FK_nomination_constituencies` FOREIGN KEY (`cid`) REFERENCES `constituencies` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table facebvotingwebfp.nomination: ~7 rows (approximately)
/*!40000 ALTER TABLE `nomination` DISABLE KEYS */;
INSERT INTO `nomination` (`id`, `fullname`, `age`, `address`, `qualification`, `annualincome`, `partyname`, `candidateimage`, `phone`, `email`, `gender`, `password`, `cid`, `status`) VALUES
	(1, 'rajeeva', '31', 'sdfhse', 'MBBS', '20000', 'bjp', 'Corner-designed-wall-mounted-mandir-design.jpg', '9874563214', 'rajeeva@gmail.com', 'Male', '123', 2, 'Pending'),
	(2, 'rajeeva', '31', 'sdfhse', 'MBBS', '20000', 'bjp', 'Corner-designed-wall-mounted-mandir-design.jpg', '9874563214', 'rajeeva@gmail.com', 'Male', '123', 2, 'Accepted'),
	(3, 'rajeeva', '31', 'sdfhse', 'MBBS', '20000', 'bjp', 'Corner-designed-wall-mounted-mandir-design.jpg', '9874563214', 'rajeeva@gmail.com', 'Male', '123', 2, 'Rejected'),
	(4, 'rajeeva', '31', 'sdfhse', 'MBBS', '20000', 'bjp', 'Corner-designed-wall-mounted-mandir-design.jpg', '9874563214', 'rajeeva@gmail.com', 'Male', '123', 2, 'Pending'),
	(5, 'rajeeva', '31', 'sdfhse', 'MBBS', '20000', 'bjp', 'Corner-designed-wall-mounted-mandir-design.jpg', '9874563214', 'rajeeva@gmail.com', 'Male', '123', 2, 'Pending'),
	(6, 'rajeeva', '31', 'sdfhse', 'MBBS', '20000', 'bjp', 'Corner-designed-wall-mounted-mandir-design.jpg', '9874563214', 'rajeeva@gmail.com', 'Male', '123', 2, 'Pending'),
	(7, 'rajeeva', '31', 'sdfhse', 'MBBS', '20000', 'bjp', 'Corner-designed-wall-mounted-mandir-design.jpg', '9874563214', 'rajeeva@gmail.com', 'Male', '123', 2, 'Pending');
/*!40000 ALTER TABLE `nomination` ENABLE KEYS */;

-- Dumping structure for table facebvotingwebfp.upcomingelections
CREATE TABLE IF NOT EXISTS `upcomingelections` (
  `id` int(11) NOT NULL auto_increment,
  `name` varchar(250) NOT NULL default '0',
  `date` varchar(250) NOT NULL default '0',
  PRIMARY KEY  (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table facebvotingwebfp.upcomingelections: ~1 rows (approximately)
/*!40000 ALTER TABLE `upcomingelections` DISABLE KEYS */;
INSERT INTO `upcomingelections` (`id`, `name`, `date`) VALUES
	(1, 'Mandya grampanchayti', '2025-09-30');
/*!40000 ALTER TABLE `upcomingelections` ENABLE KEYS */;

-- Dumping structure for table facebvotingwebfp.voters
CREATE TABLE IF NOT EXISTS `voters` (
  `id` int(11) NOT NULL auto_increment,
  `name` varchar(150) NOT NULL default '0',
  `phone` varchar(150) NOT NULL default '0',
  `gender` varchar(150) NOT NULL default '0',
  `aadharid` varchar(150) NOT NULL default '0',
  `voterid` varchar(150) NOT NULL default '0',
  `cid` int(11) NOT NULL default '0',
  `pass` varchar(150) NOT NULL default '0',
  `status` varchar(150) NOT NULL default '0',
  `email` varchar(150) NOT NULL default '0',
  `fpid` varchar(150) NOT NULL default '0',
  PRIMARY KEY  (`id`),
  KEY `FK_voters_constituencies` (`cid`),
  CONSTRAINT `FK_voters_constituencies` FOREIGN KEY (`cid`) REFERENCES `constituencies` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table facebvotingwebfp.voters: ~0 rows (approximately)
/*!40000 ALTER TABLE `voters` DISABLE KEYS */;
INSERT INTO `voters` (`id`, `name`, `phone`, `gender`, `aadharid`, `voterid`, `cid`, `pass`, `status`, `email`, `fpid`) VALUES
	(1, 'abhi', '9874563214', 'Male', '987456321412', '9874563214', 1, '123', 'voted', 'shri@gmail.com', '0');
/*!40000 ALTER TABLE `voters` ENABLE KEYS */;

-- Dumping structure for table facebvotingwebfp.votes
CREATE TABLE IF NOT EXISTS `votes` (
  `id` int(11) NOT NULL auto_increment,
  `cid` int(11) NOT NULL default '0',
  `votes` int(11) NOT NULL default '0',
  PRIMARY KEY  (`id`),
  KEY `FK_votes_candidates` (`cid`),
  CONSTRAINT `FK_votes_candidates` FOREIGN KEY (`cid`) REFERENCES `candidates` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Dumping data for table facebvotingwebfp.votes: ~2 rows (approximately)
/*!40000 ALTER TABLE `votes` DISABLE KEYS */;
INSERT INTO `votes` (`id`, `cid`, `votes`) VALUES
	(1, 1, 0),
	(2, 2, 0);
/*!40000 ALTER TABLE `votes` ENABLE KEYS */;

-- Dumping structure for trigger facebvotingwebfp.candidates_after_insert
SET @OLDTMP_SQL_MODE=@@SQL_MODE, SQL_MODE='STRICT_TRANS_TABLES,NO_AUTO_CREATE_USER,NO_ENGINE_SUBSTITUTION';
DELIMITER //
CREATE TRIGGER `candidates_after_insert` AFTER INSERT ON `candidates` FOR EACH ROW   BEGIN
insert into votes(cid,votes) values(new.id,0);
END//
DELIMITER ;
SET SQL_MODE=@OLDTMP_SQL_MODE;

/*!40101 SET SQL_MODE=IFNULL(@OLD_SQL_MODE, '') */;
/*!40014 SET FOREIGN_KEY_CHECKS=IF(@OLD_FOREIGN_KEY_CHECKS IS NULL, 1, @OLD_FOREIGN_KEY_CHECKS) */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
